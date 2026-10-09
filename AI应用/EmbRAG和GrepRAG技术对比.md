---
date: 2026-10-09
---
RAG（检索增强生成）的核心思想在[[AI技术发展概览]]中已经做过介绍：大模型本身不存储私域数据，而是通过检索接口从外部知识库中取回与问题相关的文本片段，拼入Prompt后融合生成答案。整个RAG链路中，**检索环节的质量直接决定了生成质量的上限**——检索不到或者检索错了，再强的LLM也只能"巧妇难为无米之炊"。而检索环节目前存在两条差异极大的技术路线：一条是以Embedding向量化为核心的**EmbRAG**（向量检索RAG，也叫Dense Retrieval密集检索），另一条是以关键词精确匹配为核心的**GrepRAG**（关键词检索RAG，涵盖BM25稀疏检索和Agent化的grep检索）。本文详细介绍这两种技术的实现原理、它们与LangChain等主流框架的结合方式，并从多个维度对比二者的优缺点与适用场景。

### EmbRAG：向量检索RAG

#### 核心原理

EmbRAG的理论基础是连接主义AI的**分布式表示（Distributed Representation）**：用一个Embedding模型（通常是BERT类双向编码器或LLM的Encoder变体）把任意一段文本映射为一个高维稠密向量（常见768/1024/1536维），使得**语义相近的文本在向量空间中距离相近**。检索问题因此被转化为一个纯粹的数学问题——在向量空间中寻找与查询向量最相似的TOP K个文档向量，相似度通常用余弦相似度（Cosine Similarity）或内积（Dot Product）度量。

完整的EmbRAG系统分为**离线索引构建**和**在线检索生成**两个阶段：

（1）**离线索引构建（Indexing）**：原始文档（PDF、Word、Markdown、网页等）经过加载解析、清洗后，被切分成一个个独立的语义段（Chunking），每个Chunk经Embedding模型编码为向量，连同原文和元数据（来源、页码、标题等）一起写入向量数据库，数据库内部会构建ANN（近似最近邻）索引结构以支持海量向量的快速检索。

（2）**在线检索生成（Retrieval + Generation）**：用户问题同样经Embedding模型编码为查询向量，在向量库中执行ANN检索取回TOP K（通常K=20~100）个候选Chunk；候选结果可再经Reranker重排模型（交叉编码器Cross-Encoder，将"问题+文档"拼接后联合编码打分）精排出TOP N（N=3~5）；最后将这N个Chunk作为上下文填入Prompt模板，交给LLM生成最终答案。

**快速检索的关键——ANN索引**：暴力遍历全库N条向量逐一算相似度，复杂度O(N·d)，百万级文档完全不可接受。ANN（近似最近邻）算法在索引构建阶段预先组织向量间的拓扑关系，将在线检索复杂度降到O(log N)。最主流的**HNSW**（分层可导航小世界图）算法构建多层图结构：高层稀疏节点用于大步跳跃、快速定位大致区域，低层稠密节点用于精细搜索——类似从"全国地图"逐级缩放到"街道地图"的导航过程。代价仅是牺牲极少量精度（召回率通常>95%），换取数个数量级的速度提升。

EmbRAG涉及四项关键技术，每一项都直接影响最终效果：

| 关键技术 | 说明 | 主流选择 |
| :---: | --- | --- |
| **文本切分 Chunking** | 决定语义段的完整性和粒度，过大则噪声多、过小则语义断裂，常用固定长度+重叠窗口（overlap）或按标题/句子边界递归切分 | RecursiveCharacterTextSplitter、MarkdownHeader切分、语义切分（Semantic Chunking）、父子分块（小块检索大块召回） |
| **Embedding模型** | 决定语义空间的质量，中文场景必须选中文或双语能力强的模型 | OpenAI text-embedding-3系列、通义text-embedding-v3/v4、BGE系列（bge-large-zh、bge-m3）、m3e、jina-embeddings |
| **向量数据库** | 负责向量存储与ANN检索的工程组件 | FAISS（本地库，轻量首选）、Chroma、Milvus、Qdrant、Weaviate、pgvector（PostgreSQL插件）、Elasticsearch（dense_vector字段） |
| **ANN索引算法** | 在亿级向量中做亚线性时间的近似检索 | HNSW（多层跳表式图索引，查询快、召回高、内存大）、IVF（倒排聚类，先定位簇再暴力搜索）、PQ（乘积量化，压缩向量省内存，牺牲精度） |

#### 最小实现示例

不依赖任何框架，用FAISS+sentence-transformers即可跑通EmbRAG的核心逻辑：

```python
import numpy as np
from sentence_transformers import SentenceTransformer

# 1. 离线：文档切分 + 向量化建库（生产环境应写入FAISS/Milvus等向量库）
docs = [
    "LangChain是一个用于构建LLM应用的开源框架，提供了链式调用、检索、Agent等能力",
    "BM25是经典的关键词检索算法，通过词频和逆文档频率计算相关性得分",
    "FAISS是Meta开源的向量相似度检索库，支持HNSW和IVF等索引",
]
model = SentenceTransformer("BAAI/bge-large-zh-v1.5")  # 中文Embedding模型
doc_vecs = model.encode(docs, normalize_embeddings=True)  # 归一化后内积=余弦相似度

# 2. 在线：查询编码 + TOP K检索
query = "怎么算一个词对文档有多重要？"
q_vec = model.encode(query, normalize_embeddings=True)
scores = doc_vecs @ q_vec                       # 余弦相似度
top_k = np.argsort(scores)[::-1][:2]
for i in top_k:
    print(f"{scores[i]:.4f}  {docs[i]}")
# 注意：这个问题里没有"BM25""词频"等原文关键词，但向量检索仍能命中第2条——这就是语义检索的价值
```

### GrepRAG：关键词检索RAG

GrepRAG并不依赖任何神经网络表示，而是回归信息检索（IR）领域几十年沉淀的**词法匹配（Lexical Matching）**技术。它有两种形态：一是经典的**稀疏检索**（TF-IDF/BM25+倒排索引，以Elasticsearch为代表）；二是随着Coding Agent兴起而流行的**Agentic Grep**——LLM直接调用grep/glob等文本搜索工具，在代码库或文档目录中多轮迭代检索，Claude Code、Qwen Code等主流编码Agent正是采用这种方式而**不建向量索引**。

#### 形态一：BM25稀疏检索

**快速检索的关键——倒排索引（Inverted Index）**：朴素扫描需要逐文档遍历、逐词比对，复杂度O(N·L)（N文档数×L平均长度）。倒排索引预先构建"词→文档列表"的映射，检索时只需对查询词取各Posting List的并集/交集，配合跳跃指针（Skip Pointer）加速合并，复杂度降至O(k)（k为命中文档数），百万级文档也能毫秒响应。

具体而言，正排索引是"文档→词列表"，倒排索引反过来维护"词→包含该词的文档列表（Posting List）"。构建前需要先做**分词**——英文按空格切分即可，中文则必须借助jieba等分词器（这也是中文BM25工程化的第一个坑）。

打分算法经历了从TF-IDF到BM25的演进。TF-IDF的思想是：一个词在某文档中出现次数越多（TF词频高）、在整个语料中越罕见（IDF逆文档频率高），它对该文档的区分度就越大。BM25在TF-IDF基础上做了两个关键修正，是目前Lucene/Elasticsearch的默认打分算法：

$$score(q,d)=\sum_{i=1}^{n}IDF(q_i)\cdot\frac{tf(q_i,d)\cdot(k_1+1)}{tf(q_i,d)+k_1\cdot(1-b+b\cdot\frac{|d|}{avgdl})}$$

其中（1）**词频饱和**：TF的收益是边际递减的，一个词出现10次不应该比出现5次的相关性高一倍，由参数k1（常取1.2~2.0）控制饱和速度；（2）**文档长度归一化**：长文档天然含词多，需按文档长度|d|与平均长度avgdl的比值做惩罚，由参数b（常取0.75）控制惩罚力度；IDF的经典形式为 $ln\frac{N-n(q_i)+0.5}{n(q_i)+0.5}$（N为总文档数，n为含该词的文档数）。

用rank_bm25+jieba实现中文BM25检索只需十几行：

```python
import jieba
from rank_bm25 import BM25Okapi

docs = ["BM25是经典的关键词检索算法", "FAISS支持HNSW向量索引", "LangChain封装了RAG全流程"]
tokenized_docs = [list(jieba.cut(d)) for d in docs]   # 中文必须分词
bm25 = BM25Okapi(tokenized_docs)

query = "HNSW 索引"
scores = bm25.get_scores(list(jieba.cut(query)))
best = scores.argmax()
print(docs[best])   # 精确命中含"HNSW"字样的第2条
```

#### 形态二：Agentic Grep

**快速检索的关键——LLM驱动的智能迭代**：与索引检索"一次查询返回结果"不同，Agentic Grep的快在于**用LLM的判断力代替索引的预计算**。LLM每轮根据上下文动态生成最优的正则表达式（ripgrep底层用Rust实现，百万行代码毫秒级响应），通过"广撒网→精定位→验证关联"的多轮收敛，通常在3-5轮内锁定目标，避免了全库向量化和索引维护的开销。

具体实现上，Agentic Grep把检索的主动权从"索引系统"交还给LLM：不预先建任何索引，而是给Agent注册`grep`（基于ripgrep的正则内容搜索）、`glob`（文件名模式匹配）、`read_file`等工具，由LLM自主发起"**搜索→读取→分析→缩小范围→再搜索**"的多轮循环，直到定位目标信息。例如排查一个报错时，Agent会先grep错误码找到抛出位置，再read_file阅读上下文，再grep该函数的调用方……整个过程与人类程序员排查问题的方式完全一致。

这种形态的优势在编码场景中被充分验证：代码库天然含大量**必须精确匹配的标识符**（函数名、变量名、错误码），且代码文件本身结构清晰、更新频繁，建向量索引的成本高、收益低、时效差；而ripgrep在百万行代码上的检索是毫秒级的，配合LLM的正则生成能力和多轮推理能力，实际检索精度往往**超过**向量RAG。它的代价是每次检索都要多轮LLM调用（token成本和延迟更高），且检索质量依赖LLM"会不会搜"。

### 与LangChain等框架的结合使用

LangChain将RAG链路抽象为一组标准组件，两种检索路线都能以统一的方式接入：

| RAG环节 | LangChain抽象 | 常见实现 |
| :---: | :---: | --- |
| 文档加载 | DocumentLoader | PyPDFLoader、TextLoader、UnstructuredLoader、WebBaseLoader |
| 文本切分 | TextSplitter | RecursiveCharacterTextSplitter、MarkdownHeaderTextSplitter |
| 向量化 | Embeddings | HuggingFaceBgeEmbeddings、DashScopeEmbeddings、OpenAIEmbeddings |
| 向量存储 | VectorStore | FAISS、Chroma、Milvus、Qdrant、ElasticsearchStore |
| 检索器 | **Retriever**（统一接口） | VectorStoreRetriever、BM25Retriever、EnsembleRetriever、ParentDocumentRetriever |
| 重排/压缩 | DocumentCompressor | CohereRerank、CrossEncoderReranker、EmbeddingsFilter |
| 编排 | LCEL / LangGraph | RetrievalQA链、自定义Runnable管道、Agentic RAG状态图 |

**Retriever是关键的统一抽象**：无论底层是向量检索还是BM25，对外都暴露相同的`invoke(query) -> List[Document]`接口，因此可以互相替换、组合，这是LangChain实现混合检索的基础。

#### EmbRAG in LangChain

```python
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI

# 1. 加载 -> 切分 -> 向量化 -> 建库
docs = TextLoader("knowledge.md", encoding="utf-8").load()
splitter = RecursiveCharacterTextSplitter(
    chunk_size=500, chunk_overlap=50,
    separators=["\n\n", "\n", "。", "！", "？", "；", "，", " "],  # 中文友好切分
)
chunks = splitter.split_documents(docs)
vectorstore = FAISS.from_documents(chunks, DashScopeEmbeddings(model="text-embedding-v3"))
retriever = vectorstore.as_retriever(search_type="similarity", search_kwargs={"k": 4})

# 2. LCEL编排RAG链：检索 -> 填模板 -> 生成
prompt = ChatPromptTemplate.from_template(
    "仅根据以下上下文回答问题，不知道就说不知道。\n上下文：{context}\n问题：{question}")
llm = ChatOpenAI(model="qwen-plus", base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
                 api_key="sk-xxx")
format_docs = lambda ds: "\n\n".join(d.page_content for d in ds)

rag_chain = (
    {"context": retriever | format_docs, "question": RunnablePassthrough()}
    | prompt | llm | StrOutputParser()
)
print(rag_chain.invoke("BM25和向量检索有什么区别？"))
```

#### GrepRAG（BM25）in LangChain

`BM25Retriever`内部封装了rank_bm25，用法与向量Retriever完全一致；中文场景务必替换默认的空白切分为jieba分词：

```python
import jieba
from langchain_community.retrievers import BM25Retriever

bm25_retriever = BM25Retriever.from_documents(chunks, k=4)
bm25_retriever.preprocess_func = lambda text: list(jieba.cut(text))  # 中文分词，关键！
docs = bm25_retriever.invoke("HNSW 索引原理")
```

需要注意：`BM25Retriever`是纯内存实现，文档全量驻留内存且每次查询对全库打分，只适合万级以下Chunk的原型验证；生产环境的BM25应使用`ElasticsearchStore`/`ElasticSearchBM25Retriever`，由ES集群维护倒排索引。

#### 混合检索：EnsembleRetriever + RRF

两路检索各取所长，用**RRF（Reciprocal Rank Fusion倒数排名融合）**合并结果——不看两路得分的绝对值（BM25分数和余弦相似度量纲完全不同，无法直接相加），只看排名：每个文档的最终得分为 $\sum_r \frac{w_r}{rank_r+c}$（r为检索路，w为权重，c默认60用于平滑头部排名优势）。这也是当前工业界RAG的标准配置：

```python
from langchain_community.retrievers import EnsembleRetriever

ensemble_retriever = EnsembleRetriever(
    retrievers=[bm25_retriever, vectorstore.as_retriever(search_kwargs={"k": 10})],
    weights=[0.3, 0.7],   # 关键词0.3 + 向量0.7，按业务调
)
docs = ensemble_retriever.invoke("FAISS的HNSW索引怎么理解？")
```

再往后接一层Reranker精排（`ContextualCompressionRetriever` + CrossEncoder，如bge-reranker-v2-m3），即构成"**粗召回（双路）→ 精排（Cross-Encoder）→ 生成**"的完整工业级RAG管道，与[[AI技术发展概览]]中提到的"模糊检索+精确检索"双重检索方式一一对应。

#### Agentic RAG：把grep注册为LangGraph工具

GrepRAG与Agent框架的结合更为自然——grep本身就是一个Tool：

```python
import subprocess
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

@tool
def grep_search(pattern: str, path: str = ".", file_glob: str = "") -> str:
    """用ripgrep正则搜索文件内容，pattern为正则表达式，file_glob如 *.py"""
    cmd = ["rg", "-n", "--max-count", "100"]
    if file_glob:
        cmd += ["--glob", file_glob]
    cmd += [pattern, path]
    return subprocess.run(cmd, capture_output=True, text=True).stdout or "无匹配结果"

@tool
def read_file(path: str) -> str:
    """读取指定文件的完整内容"""
    return open(path, encoding="utf-8").read()

agent = create_react_agent(llm, tools=[grep_search, read_file])
agent.invoke({"messages": [("user", "找出项目里所有调用了BM25Retriever的地方并解释用法")]})
```

LLM在Agent-Loop中自主决定搜什么、读哪个文件、下一步怎么缩小范围，实现无索引的Agentic检索。除LangChain/LangGraph外，LlamaIndex（NodePostprocessor/Rerank体系更精细）、Dify与RAGFlow（低代码平台，内置切分-向量化-混合检索-重排全流程可视化编排）、Haystack等框架对两种检索路线也都有等价支持，原理完全相通。

### 两种技术优缺点对比

| 对比维度 | EmbRAG（向量检索） | GrepRAG（关键词检索） |
| --- | --- | --- |
| 匹配原理 | 语义相似度（稠密向量空间距离） | 词法精确匹配（倒排索引/正则） |
| 语义理解 | ✅ 强，支持同义改写、口语化提问、跨语言 | ❌ 弱，"番茄"搜不到"西红柿" |
| 精确匹配 | ❌ 弱，专有名词、ID、错误码易漏检/错检 | ✅ 强，字面命中即召回，几乎零漏检 |
| 可解释性 | ❌ 黑盒，"为什么召回这条"难以说明 | ✅ 白盒，命中了哪些词一目了然 |
| 索引构建成本 | 高：全库过Embedding模型（GPU/API费用+耗时） | 低：分词建倒排索引（BM25）或零索引（grep） |
| 增量更新成本 | 较高：新文档需重新向量化，语义漂移需整库重嵌（换模型=全量重建） | 极低：新文档即插即用，grep更是天然实时 |
| 基础设施 | 需Embedding模型+向量库，组件多 | BM25仅需ES/内存库；grep只需ripgrep二进制 |
| 存储开销 | 大（每Chunk一条千维浮点向量） | 小（倒排索引）或无（grep直接搜原文件） |
| 查询延迟 | 毫秒级（ANN） | 毫秒级（倒排）；Agentic grep为秒级（多轮LLM调用） |
| 查询token成本 | 低（单次检索+单次生成） | BM25低；Agentic grep高（每轮搜索都消耗LLM token） |
| 长尾/新词 | ❌ 训练语料没见过的词嵌入质量差 | ✅ 只要字面出现就能命中 |
| 中文适配 | 取决于Embedding模型多语言能力 | 依赖分词器质量，分词错=检索错 |
| 幻觉风险 | 召回语义相近但事实无关的内容 → 间接诱发幻觉 | 召回精确，但覆盖面窄可能导致"无米下锅" |

**EmbRAG的优点**概括为三点：（1）**语义泛化**——用户不需要知道知识库里的原话，用自己的语言甚至另一种语言提问都能召回，这是问答类产品体验的根本保障；（2）**工程成熟**——切分、嵌入、向量库、重排、评估（RAGAS等）整条工具链高度标准化；（3）**一次索引多次查询**，在线检索只有一次向量编码+ANN查询，延迟和成本都稳定。**缺点**同样明显：（1）对**精确实体不敏感**，型号、编号、人名、错误码这类"一字之差含义全变"的token在语义空间里几乎重合，是向量检索的经典失败案例；（2）**索引重、更新贵**，换Embedding模型意味着全库重建；（3）**chunk边界切割语义**，表格、代码、跨段落逻辑常被切碎；（4）检索过程是黑盒，坏case难以归因。Anthropic的Contextual Retrieval实验也印证了单靠向量的局限：给每个Chunk补充上下文后再嵌入可降低35%的检索失败率，而**叠加Contextual BM25后降到49%、再加重排降到67%**——关键词信号始终不可被向量完全替代。

**GrepRAG（BM25）的优点**：（1）**精确可靠**，术语、代码、编号场景下召回率接近100%且不会"语义漂移"；（2）**便宜轻量**，无需GPU、无需Embedding API，索引构建快、增量更新近乎零成本；（3）**完全可解释**，便于审计和调试，这在法律、医疗、金融等合规敏感场景是硬需求。**缺点**：（1）**零语义理解**，同义词、上下位词、错别字、句式改写全部失效，用户提问方式稍偏就颗粒无收；（2）**中文强依赖分词质量**；（3）BM25对超长文档和超大语料需要ES级别的工程支撑；而**Agentic grep的缺点**则是延迟和token成本高（一个问题可能触发5~10轮工具调用），且检索策略好坏取决于LLM自身能力，稳定性弱于确定性的索引检索。

### 适用范围与场景选型

#### 场景速查表

| 场景 | 推荐路线 | 核心原因 |
| :--- | :---: | :--- |
| 自然语言问答 / 客服 / 导购 | ✅ EmbRAG | 用户表述五花八门，语义泛化是第一需求 |
| 跨语言检索（中问英答） | ✅ EmbRAG | 多语言Embedding天然支持，BM25无能为力 |
| 海量非结构化文本的主题检索 | ✅ EmbRAG | 论文、报告、新闻等场景需要概念级匹配 |
| 相似内容推荐 | ✅ EmbRAG | "找观点相近的段落"本质就是向量近邻查询 |
| 代码库检索 / 编码Agent | ✅ GrepRAG | 标识符必须精确匹配，Claude Code等均采用此路线 |
| 错误排查 / 日志分析 | ✅ GrepRAG | 错误码和堆栈关键字，字面匹配就是最优解 |
| 法律 / 医疗 / 财务等强合规文档 | ✅ GrepRAG | 条款编号要求逐字精确，检索过程可解释可审计 |
| 产品型号、订单号等实体查询 | ✅ GrepRAG | 实体密集型场景下精确匹配远优于语义近似 |
| 轻量 / 边缘 / 本地部署 | ✅ GrepRAG | 无需GPU和向量库，ripgrep或内存BM25即可运行 |

#### 生产环境的最佳实践：混合检索

工程上的最优解几乎都是**混合检索**，标准管道如下：

> **BM25保底精确匹配 + 向量负责语义泛化** → RRF融合 → Cross-Encoder重排 → TOP N进Prompt

权重和K值用RAGAS等评估框架在真实query集上调优。

#### 值得关注的演进方向

- **bge-m3**：一次前向同时输出dense、sparse（学习式词权重，可视为神经BM25）和ColBERT三路表示，在模型层面统一了两种路线
- **Elasticsearch / Milvus 原生hybrid search**：一套引擎同时维护倒排索引和HNSW索引
- **PageIndex**：[[AI技术发展概览]]中介绍的"LLM沿目录树多轮定位"，可视为Agentic检索思想在文档问答上的应用
- **GraphRAG**：引入知识图谱补足两种方法都缺失的"实体关系推理"能力

> [!tip] 一句话总结
> **问"意思"用EmbRAG，找"字面"用GrepRAG，生产系统两个都要，中间用RRF和Reranker缝合**。检索路线没有银弹，只有与数据形态、查询模式和工程约束相匹配的选择。
