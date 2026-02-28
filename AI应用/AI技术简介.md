---
date: 2026-02-27
---



何为AI？AI如何产生->模式学习->通用学习
传统的AI技术 -> 模式学习->机器学习->深度学习->大模型（快速过）

AI infra + 微调/RAG + AI agent （详细介绍）

模型智力基础 + 认知/经验/工具

AI infra
第一层：硬件、GPU、网络、高速存取
第二层：驱动、CUDA、kernel Launch、stream
第三层：操作系统内核
第四层：网络、带宽
第五层：通信库、NCCL、MPI
第六层：容器化技术、Docker、container
第七层：推理框架、Pytorch、VLLM
第八层：模型压缩、量化、低精度、AWQ、FP8
第九层：模型结构、transformer、MoE、DSA、GQA、KV  cache、Parallel、pipeline
第十层：服务化与接口、FastAPI、Async
第十一层：状态与存储系统、redis、vector

中文通用 qwen2.5
英文通用llama3.2
其他 deepseek r1

微调Lora、SFT、RL、RLHF、RAG、Agent

 微调：Full Fine Tuning、PEFT（LoRA）

RAG

显卡性能指标（容量、显存、带宽、ECC），消费级和工业级显卡对比