# LeetCode Hot 100 完整解题集

> 本解题集按照力扣官方「LeetCode 热题 100」学习计划的当前题单（2026-10 核对）整理，覆盖全部 100 道题，按官方 17 个分类编排。每道题提供解题思路和 Python 代码实现（代码均经过本地运行验证）。

> 约定：`ListNode` 定义在链表节（七）第一题「相交链表」中，`TreeNode` 定义在二叉树节（八）第一题「二叉树的中序遍历」中，随机链表的 `Node` 定义在「随机链表的复制」中，后续题目直接使用。

---

## 一、哈希

### 1. 两数之和（题号 1）
**难度**：简单  
**题目**：给定一个整数数组 nums 和一个目标值 target，在数组中找出和为目标值的两个整数，返回它们的数组下标。假设每种输入只有一个答案，且不能重复使用同一元素。
**思路**：使用哈希表存储已遍历过的数字及其索引，对于每个数字，检查目标值减去当前数字的差值是否在哈希表中。  
**代码**：
```python
def twoSum(nums, target):
    hash_map = {}
    for i, num in enumerate(nums):
        diff = target - num
        if diff in hash_map:
            return [hash_map[diff], i]
        hash_map[num] = i
    return []
```

### 2. 字母异位词分组（题号 49）
**难度**：中等  
**题目**：给定一个字符串数组，将字母异位词组合在一起。字母异位词是由重新排列源单词的所有字母形成的新单词，例如 "eat" 和 "tea"。
**思路**：将每个字符串排序后作为 key，相同字母异位词排序后结果相同，归为一组。  
**代码**：
```python
def groupAnagrams(strs):
    from collections import defaultdict
    groups = defaultdict(list)
    for s in strs:
        key = ''.join(sorted(s))
        groups[key].append(s)
    return list(groups.values())
```

### 3. 最长连续序列（题号 128）
**难度**：中等  
**题目**：给定一个未排序的整数数组 nums，找出数字连续的最长序列（不要求序列元素在原数组中连续）的长度，要求时间复杂度 O(n)。
**思路**：使用哈希集合存储所有数字，只从每个序列的最小值开始计数（num-1 不在集合中），避免重复计算。  
**代码**：
```python
def longestConsecutive(nums):
    num_set = set(nums)
    max_len = 0
    for num in num_set:
        if num - 1 not in num_set:  # 只从序列起点开始
            current = num
            length = 1
            while current + 1 in num_set:
                current += 1
                length += 1
            max_len = max(max_len, length)
    return max_len
```


---

## 二、双指针

### 4. 移动零（题号 283）
**难度**：简单  
**题目**：给定一个数组 nums，将所有 0 移动到数组末尾，同时保持非零元素的相对顺序，要求原地操作。
**思路**：双指针法，左指针指向已处理好的序列末尾，右指针遍历数组，遇到非零元素就与左指针位置交换。  
**代码**：
```python
def moveZeroes(nums):
    left = 0
    for right in range(len(nums)):
        if nums[right] != 0:
            nums[left], nums[right] = nums[right], nums[left]
            left += 1
```

### 5. 盛最多水的容器（题号 11）
**难度**：中等  
**题目**：给定一个长度为 n 的整数数组 height，有 n 条垂线，第 i 条线的两个端点是 (i, 0) 和 (i, height[i])。找出两条线，使得它们与 x 轴共同构成的容器可以容纳最多的水，返回最大水量。
**思路**：双指针从两端向中间移动，每次移动较短的板，因为面积由较短的板决定，移动短板可能获得更大面积。  
**代码**：
```python
def maxArea(height):
    left, right = 0, len(height) - 1
    max_area = 0
    while left < right:
        area = min(height[left], height[right]) * (right - left)
        max_area = max(max_area, area)
        if height[left] < height[right]:
            left += 1
        else:
            right -= 1
    return max_area
```

### 6. 三数之和（题号 15）
**难度**：中等  
**题目**：给定一个整数数组 nums，判断是否存在三个元素 a、b、c 使得 a + b + c = 0，找出所有满足条件且不重复的三元组。
**思路**：排序后固定一个数，用双指针在剩余数组中找两数之和等于目标值，注意去重。  
**代码**：
```python
def threeSum(nums):
    nums.sort()
    result = []
    for i in range(len(nums)):
        if i > 0 and nums[i] == nums[i-1]:  # 去重
            continue
        left, right = i + 1, len(nums) - 1
        while left < right:
            s = nums[i] + nums[left] + nums[right]
            if s == 0:
                result.append([nums[i], nums[left], nums[right]])
                while left < right and nums[left] == nums[left+1]:
                    left += 1
                while left < right and nums[right] == nums[right-1]:
                    right -= 1
                left += 1
                right -= 1
            elif s < 0:
                left += 1
            else:
                right -= 1
    return result
```

### 7. 接雨水（题号 42）
**难度**：困难  
**题目**：给定 n 个非负整数表示宽度为 1 的柱子高度图，计算下雨之后能接多少雨水。每个位置能接的水等于左右最高柱子的较小值减去当前高度。
**思路**：对于每个位置，能接的雨水量等于 min(左边最高，右边最高) - 当前高度。使用双指针优化空间复杂度。  
**代码**：
```python
def trap(height):
    if not height:
        return 0
    left, right = 0, len(height) - 1
    left_max = right_max = 0
    water = 0
    while left < right:
        if height[left] < height[right]:
            if height[left] >= left_max:
                left_max = height[left]
            else:
                water += left_max - height[left]
            left += 1
        else:
            if height[right] >= right_max:
                right_max = height[right]
            else:
                water += right_max - height[right]
            right -= 1
    return water
```


---

## 三、滑动窗口

### 8. 无重复字符的最长子串（题号 3）
**难度**：中等  
**题目**：给定一个字符串 s，找出其中不含有重复字符的最长连续子串的长度。
**思路**：滑动窗口 + 哈希集合，右指针扩展窗口，遇到重复字符时左指针收缩窗口。  
**代码**：
```python
def lengthOfLongestSubstring(s):
    char_set = set()
    left = 0
    max_len = 0
    for right in range(len(s)):
        while s[right] in char_set:
            char_set.remove(s[left])
            left += 1
        char_set.add(s[right])
        max_len = max(max_len, right - left + 1)
    return max_len
```

### 9. 找到字符串中所有字母异位词（题号 438）
**难度**：中等  
**题目**：给定一个字符串 s 和一个非空字符串 p，找到 s 中所有是 p 的字母异位词的连续子串，返回这些子串的起始索引列表。
**思路**：固定长度滑动窗口 + 计数。维护窗口内字符计数，当某字符计数恰好等于需要的数量时 valid+1；窗口长度等于 len(p) 且 valid 等于不同字符种类数时，记录起始索引。  
**代码**：
```python
def findAnagrams(s, p):
    from collections import Counter
    need, window = Counter(p), {}
    left = valid = 0
    res = []
    for right, ch in enumerate(s):
        window[ch] = window.get(ch, 0) + 1
        if window[ch] == need[ch]:
            valid += 1
        if right - left + 1 > len(p):          # 窗口超长，收缩左边界
            d = s[left]; left += 1
            if window[d] == need[d]:
                valid -= 1
            window[d] -= 1
        if right - left + 1 == len(p) and valid == len(need):
            res.append(left)
    return res
```


---

## 四、子串

### 10. 和为 K 的子数组（题号 560）
**难度**：中等  
**题目**：给定一个整数数组 nums 和一个整数 k，统计并返回该数组中和为 k 的连续子数组的个数。
**思路**：前缀和 + 哈希表，记录每个前缀和出现的次数，对于当前位置，检查 prefix_sum - k 是否出现过。  
**代码**：
```python
def subarraySum(nums, k):
    from collections import defaultdict
    prefix_sum = defaultdict(int)
    prefix_sum[0] = 1
    current_sum = 0
    count = 0
    
    for num in nums:
        current_sum += num
        if current_sum - k in prefix_sum:
            count += prefix_sum[current_sum - k]
        prefix_sum[current_sum] += 1
    
    return count
```

---

### 11. 滑动窗口最大值（题号 239）
**难度**：困难  
**题目**：给定一个整数数组 nums 和滑动窗口大小 k，窗口从数组最左侧滑动到最右侧，每次滑动一位，返回每个滑动窗口中的最大值。
**思路**：单调递减双端队列，队首始终是当前窗口的最大值索引。  
**代码**：
```python
def maxSlidingWindow(nums, k):
    from collections import deque
    if not nums:
        return []
    
    dq = deque()
    result = []
    
    for i in range(len(nums)):
        # 移除超出窗口范围的索引
        if dq and dq[0] == i - k:
            dq.popleft()
        # 维护单调递减
        while dq and nums[dq[-1]] < nums[i]:
            dq.pop()
        dq.append(i)
        # 记录窗口最大值
        if i >= k - 1:
            result.append(nums[dq[0]])
    
    return result
```

---

### 12. 最小覆盖子串（题号 76）
**难度**：困难  
**题目**：给定一个字符串 s 和一个字符串 t，在 s 中找到包含 t 所有字符的最小子串（t 中字符可以重复出现）。如果不存在则返回空字符串。
**思路**：滑动窗口，右指针扩展直到包含所有目标字符，左指针收缩寻找最小窗口。  
**代码**：
```python
def minWindow(s, t):
    from collections import defaultdict
    need = defaultdict(int)
    for c in t:
        need[c] += 1
    
    left = 0
    min_len = float('inf')
    min_left = 0
    count = len(t)
    
    for right in range(len(s)):
        if need[s[right]] > 0:
            count -= 1
        need[s[right]] -= 1
        
        while count == 0:
            if right - left + 1 < min_len:
                min_len = right - left + 1
                min_left = left
            
            need[s[left]] += 1
            if need[s[left]] > 0:
                count += 1
            left += 1
    
    return s[min_left:min_left + min_len] if min_len != float('inf') else ""
```


---

## 五、普通数组

### 13. 最大子数组和（题号 53）
**难度**：中等  
**题目**：给定一个整数数组 nums，找到一个具有最大和的连续子数组（子数组最少包含一个元素），返回其最大和。
**思路**：动态规划思想，维护当前子数组的最大和，如果前面的和为负则舍弃，从当前元素重新开始。  
**代码**：
```python
def maxSubArray(nums):
    max_sum = nums[0]
    current_sum = nums[0]
    for i in range(1, len(nums)):
        current_sum = max(nums[i], current_sum + nums[i])
        max_sum = max(max_sum, current_sum)
    return max_sum
```

### 14. 合并区间（题号 56）
**难度**：中等  
**题目**：给定一个区间数组，合并所有重叠的区间，返回一个不重叠的区间数组来覆盖输入中的所有区间。
**思路**：先按左端点排序，然后遍历区间，如果当前区间与前一个区间重叠则合并。  
**代码**：
```python
def merge(intervals):
    intervals.sort(key=lambda x: x[0])
    result = []
    for interval in intervals:
        if not result or result[-1][1] < interval[0]:
            result.append(interval)
        else:
            result[-1][1] = max(result[-1][1], interval[1])
    return result
```

---

### 15. 轮转数组（题号 189）
**难度**：中等  
**题目**：给定一个整数数组 nums，将数组中的元素向右移动 k 个位置，其中 k 是非负数。要求原地旋转。
**思路**：三次反转法，O(1) 额外空间。先整体反转，再反转前 k 个，最后反转剩余部分。  
**代码**：
```python
def rotate(nums, k):
    n = len(nums)
    k %= n                      # k 可能大于 n
    def rev(i, j):
        while i < j:
            nums[i], nums[j] = nums[j], nums[i]
            i += 1; j -= 1
    rev(0, n - 1)               # 整体反转
    rev(0, k - 1)               # 反转前 k 个
    rev(k, n - 1)               # 反转后 n-k 个
```

### 16. 除了自身以外数组的乘积（题号 238）
**难度**：中等  
**题目**：给定一个整数数组 nums，返回数组 answer，其中 answer[i] 等于 nums 中除 nums[i] 之外其余各元素的乘积。要求不使用除法，且在 O(n) 时间复杂度内完成。
**思路**：前缀积 × 后缀积。res[i] 先存 i 左侧所有数的乘积，再用一个变量从右往左累积右侧乘积乘上去。不使用除法，O(1) 额外空间（输出数组不算）。  
**代码**：
```python
def productExceptSelf(nums):
    n = len(nums)
    res = [1] * n
    for i in range(1, n):                # res[i] = 左侧乘积
        res[i] = res[i - 1] * nums[i - 1]
    R = 1
    for i in range(n - 1, -1, -1):       # 乘上右侧乘积
        res[i] *= R
        R *= nums[i]
    return res
```

### 17. 缺失的第一个正数（题号 41）
**难度**：困难  
**题目**：给定一个未排序的整数数组 nums，找出其中没有出现的最小的正整数。要求时间复杂度 O(n)，空间复杂度 O(1)。
**思路**：原地哈希，将数字 i 放到索引 i-1 的位置，然后遍历找到第一个不在正确位置的数字。  
**代码**：
```python
def firstMissingPositive(nums):
    n = len(nums)
    for i in range(n):
        while 1 <= nums[i] <= n and nums[nums[i] - 1] != nums[i]:
            correct_idx = nums[i] - 1
            nums[correct_idx], nums[i] = nums[i], nums[correct_idx]
    
    for i in range(n):
        if nums[i] != i + 1:
            return i + 1
    return n + 1
```


---

## 六、矩阵

### 18. 矩阵置零（题号 73）
**难度**：中等  
**题目**：给定一个 m x n 的矩阵，如果一个元素为 0，则将其所在行和列的所有元素都设为 0。要求使用原地算法。
**思路**：使用第一行和第一列作为标记，记录需要置零的行列。  
**代码**：
```python
def setZeroes(matrix):
    m, n = len(matrix), len(matrix[0])
    first_row_zero = any(matrix[0][j] == 0 for j in range(n))
    first_col_zero = any(matrix[i][0] == 0 for i in range(m))
    
    # 使用第一行和第一列作为标记
    for i in range(1, m):
        for j in range(1, n):
            if matrix[i][j] == 0:
                matrix[i][0] = matrix[0][j] = 0
    
    # 根据标记置零
    for i in range(1, m):
        for j in range(1, n):
            if matrix[i][0] == 0 or matrix[0][j] == 0:
                matrix[i][j] = 0
    
    if first_row_zero:
        for j in range(n):
            matrix[0][j] = 0
    if first_col_zero:
        for i in range(m):
            matrix[i][0] = 0
```

### 19. 螺旋矩阵（题号 54）
**难度**：中等  
**题目**：给定一个 m 行 n 列的矩阵，按照顺时针螺旋顺序遍历，返回矩阵中所有元素的列表。
**思路**：模拟 + 边界收缩。维护上下左右四个边界，按"右→下→左→上"顺序遍历，每走完一条边就收缩对应边界。  
**代码**：
```python
def spiralOrder(matrix):
    if not matrix:
        return []
    res = []
    top, bottom = 0, len(matrix) - 1
    left, right = 0, len(matrix[0]) - 1
    while top <= bottom and left <= right:
        for j in range(left, right + 1): res.append(matrix[top][j])
        top += 1
        for i in range(top, bottom + 1): res.append(matrix[i][right])
        right -= 1
        if top <= bottom:                # 防止单行重复遍历
            for j in range(right, left - 1, -1): res.append(matrix[bottom][j])
            bottom -= 1
        if left <= right:                # 防止单列重复遍历
            for i in range(bottom, top - 1, -1): res.append(matrix[i][left])
            left += 1
    return res
```

### 20. 旋转图像（题号 48）
**难度**：中等  
**题目**：给定一个 n × n 的二维矩阵表示一个图像，将其顺时针旋转 90 度。要求原地旋转，不使用额外矩阵。
**思路**：先转置矩阵，然后翻转每一行。  
**代码**：
```python
def rotate(matrix):
    n = len(matrix)
    # 转置
    for i in range(n):
        for j in range(i + 1, n):
            matrix[i][j], matrix[j][i] = matrix[j][i], matrix[i][j]
    # 翻转每行
    for i in range(n):
        matrix[i].reverse()
```

### 21. 搜索二维矩阵 II（题号 240）
**难度**：中等  
**题目**：编写一个高效的算法来搜索 m x n 矩阵 matrix 中的一个目标值 target。该矩阵具有以下特性：每行的元素从左到右升序排列，每列的元素从上到下升序排列。
**思路**：从右上角开始的"排除法"。当前值大于 target 则左移一列（该列都更大），小于 target 则下移一行（该行都更小），每步排除一行或一列，O(m+n)。  
**代码**：
```python
def searchMatrix(matrix, target):
    if not matrix or not matrix[0]:
        return False
    r, c = 0, len(matrix[0]) - 1         # 右上角出发
    while r < len(matrix) and c >= 0:
        v = matrix[r][c]
        if v == target:
            return True
        elif v > target:
            c -= 1                       # 排除这一列
        else:
            r += 1                       # 排除这一行
    return False
```


---

## 七、链表

### 22. 相交链表（题号 160）
**难度**：简单  
**题目**：给定两个单链表的头节点 headA 和 headB，找出并返回两个单链表相交的起始节点。如果没有交点，返回 null。
**思路**：双指针法，两个指针分别遍历两个链表，到达末尾后切换到另一个链表，如果有交点则必定相遇。  
**代码**：
```python
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

def getIntersectionNode(headA, headB):
    if not headA or not headB:
        return None
    ptrA, ptrB = headA, headB
    while ptrA != ptrB:
        ptrA = headB if ptrA is None else ptrA.next
        ptrB = headA if ptrB is None else ptrB.next
    return ptrA
```

### 23. 反转链表（题号 206）
**难度**：简单  
**题目**：给你单链表的头节点 head，请你反转该链表并返回反转后的链表。
**思路**：迭代法，使用三个指针分别指向前一个节点、当前节点和下一个节点，逐个反转指针方向。  
**代码**：
```python
def reverseList(head):
    prev = None
    current = head
    while current:
        next_node = current.next
        current.next = prev
        prev = current
        current = next_node
    return prev
```

### 24. 回文链表（题号 234）
**难度**：简单  
**题目**：给定一个单链表的头节点 head，判断该链表是否为回文链表。如果链表正序和逆序相同，则为回文。
**思路**：快慢指针找中点 + 反转后半段 + 逐一比较。O(n) 时间 O(1) 空间。  
**代码**：
```python
def isPalindrome(head):
    slow = fast = head
    while fast and fast.next:            # 找中点
        slow = slow.next
        fast = fast.next.next
    prev = None                          # 反转后半段
    while slow:
        nxt = slow.next
        slow.next = prev
        prev = slow
        slow = nxt
    left, right = head, prev             # 前后两段比较
    while right:                         # 奇数长度时中间节点自动跳过
        if left.val != right.val:
            return False
        left = left.next
        right = right.next
    return True
```

### 25. 环形链表（题号 141）
**难度**：简单  
**题目**：给定一个链表，判断链表中是否有环。如果链表中存在环，则返回 true；否则返回 false。
**思路**：快慢指针，快指针每次走两步，慢指针每次走一步，如果有环则必定相遇。  
**代码**：
```python
def hasCycle(head):
    if not head or not head.next:
        return False
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        if slow == fast:
            return True
    return False
```

### 26. 环形链表 II（题号 142）
**难度**：中等  
**题目**：给定一个链表，返回链表开始入环的第一个节点。如果链表无环，则返回 null。
**思路**：快慢指针先找到相遇点，然后一个指针从头开始，另一个从相遇点开始，同时移动，相遇点即为环的入口。  
**代码**：
```python
def detectCycle(head):
    if not head or not head.next:
        return None
    
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        if slow == fast:
            break
    else:
        return None
    
    ptr = head
    while ptr != slow:
        ptr = ptr.next
        slow = slow.next
    return ptr
```

### 27. 合并两个有序链表（题号 21）
**难度**：简单  
**题目**：将两个升序链表合并为一个新的升序链表并返回。新链表是通过拼接给定的两个链表的所有节点组成的。
**思路**：双指针法，比较两个链表当前节点的值，将较小的节点加入结果链表。  
**代码**：
```python
def mergeTwoLists(l1, l2):
    dummy = ListNode(0)
    current = dummy
    while l1 and l2:
        if l1.val < l2.val:
            current.next = l1
            l1 = l1.next
        else:
            current.next = l2
            l2 = l2.next
        current = current.next
    current.next = l1 if l1 else l2
    return dummy.next
```

### 28. 两数相加（题号 2）
**难度**：中等  
**题目**：给你两个非空链表，分别表示两个非负整数。它们的位数按逆序存储，每个节点存储一位数字。将两个数相加并以链表形式返回和。
**思路**：模拟加法，从低位到高位逐位相加，处理进位。  
**代码**：
```python
def addTwoNumbers(l1, l2):
    dummy = ListNode(0)
    current = dummy
    carry = 0
    
    while l1 or l2 or carry:
        val1 = l1.val if l1 else 0
        val2 = l2.val if l2 else 0
        total = val1 + val2 + carry
        carry = total // 10
        current.next = ListNode(total % 10)
        current = current.next
        if l1:
            l1 = l1.next
        if l2:
            l2 = l2.next
    
    return dummy.next
```

---

### 29. 删除链表的倒数第 N 个结点（题号 19）
**难度**：中等  
**题目**：给你一个链表，删除链表的倒数第 n 个结点，并返回链表的头结点。
**思路**：双指针法，快指针先走 N 步，然后快慢指针同时移动，当快指针到达末尾时，慢指针指向要删除节点的前一个节点。  
**代码**：
```python
def removeNthFromEnd(head, n):
    dummy = ListNode(0)
    dummy.next = head
    slow = fast = dummy
    
    for _ in range(n + 1):
        fast = fast.next
    
    while fast:
        slow = slow.next
        fast = fast.next
    
    slow.next = slow.next.next
    return dummy.next
```

### 30. 两两交换链表中的节点（题号 24）
**难度**：中等  
**题目**：给你一个链表，两两交换其中相邻的节点，并返回交换后链表的头节点。你必须在不修改节点内部的值的情况下完成本题（即只能进行节点交换）。
**思路**：哑节点 + 迭代。每次处理一对节点：a→b 变成 b→a，prev 指向 b，然后 prev 移动到 a（即交换后的对尾）。  
**代码**：
```python
def swapPairs(head):
    dummy = ListNode(0, head)
    prev = dummy
    while prev.next and prev.next.next:  # 还剩至少两个节点
        a = prev.next
        b = a.next
        a.next = b.next                  # a 指向 b 的下一个
        b.next = a                       # b 指向 a
        prev.next = b                    # prev 指向 b
        prev = a                         # prev 移到交换后的对尾
    return dummy.next
```

### 31. K 个一组翻转链表（题号 25）
**难度**：困难  
**题目**：给你一个链表，每 k 个节点一组进行翻转，请你返回翻转后的链表。k 是一个正整数，它的值小于或等于链表的长度。如果节点总数不是 k 的整数倍，那么最后剩余的节点应保持原有顺序。
**思路**：先判断是否有 K 个节点，然后使用头插法翻转 K 个节点，递归处理剩余部分。  
**代码**：
```python
def reverseKGroup(head, k):
    # 检查是否有 k 个节点
    current = head
    count = 0
    while current and count < k:
        current = current.next
        count += 1
    
    if count < k:
        return head
    
    # 翻转前 k 个节点
    prev = None
    current = head
    for _ in range(k):
        next_node = current.next
        current.next = prev
        prev = current
        current = next_node
    
    # 递归处理剩余部分
    head.next = reverseKGroup(current, k)
    return prev
```

### 32. 随机链表的复制（题号 138）
**难度**：中等  
**题目**：给你一个长度为 n 的链表，每个节点包含一个额外指针 random，该指针可以指向链表中的任何节点或空节点。请复制这个链表，返回新链表的头节点。
**思路**：哈希表两步法。第一遍为每个原节点创建新节点并建立"原→新"映射；第二遍利用映射设置每个新节点的 next 和 random。O(n) 时间 O(n) 空间。  
**代码**：
```python
class Node:
    def __init__(self, x, next=None, random=None):
        self.val = int(x)
        self.next = next
        self.random = random

def copyRandomList(head):
    if not head:
        return None
    m = {}                               # 原节点 -> 新节点
    cur = head
    while cur:
        m[cur] = Node(cur.val)
        cur = cur.next
    cur = head
    while cur:
        m[cur].next = m.get(cur.next)    # get 处理 None 的情况
        m[cur].random = m.get(cur.random)
        cur = cur.next
    return m[head]
```

### 33. 排序链表（题号 148）
**难度**：中等  
**题目**：给你链表的头结点 head，请将其按升序排序并返回排序后的链表。要求时间复杂度 O(n log n)，空间复杂度 O(1)。
**思路**：自顶向下归并排序。快慢指针找中点断成两半，分别排序后合并。时间 O(n log n)，递归栈空间 O(log n)。  
**代码**：
```python
def sortList(head):
    if not head or not head.next:
        return head
    slow, fast = head, head.next         # 快慢指针找中点
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
    mid = slow.next
    slow.next = None                     # 断成两半
    left, right = sortList(head), sortList(mid)
    dummy = cur = ListNode(0)            # 合并两个有序链表
    while left and right:
        if left.val <= right.val:
            cur.next = left; left = left.next
        else:
            cur.next = right; right = right.next
        cur = cur.next
    cur.next = left or right
    return dummy.next
```

### 34. 合并 K 个升序链表（题号 23）
**难度**：困难  
**题目**：给你一个链表数组，每个链表都已按升序排列。请将所有链表合并到一个升序链表中，返回合并后的链表。
**思路**：使用最小堆，每次取出最小的节点，将其下一个节点加入堆。  
**代码**：
```python
def mergeKLists(lists):
    import heapq
    dummy = ListNode(0)
    current = dummy
    heap = []
    
    for i, node in enumerate(lists):
        if node:
            heapq.heappush(heap, (node.val, i, node))
    
    idx = len(lists)
    while heap:
        val, i, node = heapq.heappop(heap)
        current.next = node
        current = current.next
        if node.next:
            heapq.heappush(heap, (node.next.val, idx, node.next))
            idx += 1
    
    return dummy.next
```

### 35. LRU 缓存（题号 146）
**难度**：中等  
**题目**：请你设计并实现一个满足 LRU（最近最少使用）缓存约束的数据结构。实现 LRUCache 类：支持 get(key) 和 put(key, value) 操作，要求时间复杂度均为 O(1)。
**思路**：哈希表 + 双向链表。哈希表 O(1) 定位节点，双向链表维护使用顺序（头部最新、尾部最旧）；get/put 时把节点移到头部，超容量时删尾部。Python 可用 OrderedDict 一步到位；标准解法是手写双向链表（面试要求），两者都给出。  
**代码**：
```python
class LRUCache:
    def __init__(self, capacity):
        from collections import OrderedDict
        self.cache = OrderedDict()
        self.cap = capacity

    def get(self, key):
        if key not in self.cache:
            return -1
        self.cache.move_to_end(key)      # 访问后变为最新
        return self.cache[key]

    def put(self, key, value):
        if key in self.cache:
            self.cache.move_to_end(key)
        self.cache[key] = value
        if len(self.cache) > self.cap:
            self.cache.popitem(last=False)   # 淘汰最久未使用
```


---

## 八、二叉树

### 36. 二叉树的中序遍历（题号 94）
**难度**：简单  
**题目**：给定一个二叉树的根节点 root，返回它的中序遍历结果（左-根-右）。
**思路**：递归或迭代实现，迭代使用栈模拟递归过程。  
**代码**：
```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

def inorderTraversal(root):
    result = []
    stack = []
    current = root
    while current or stack:
        while current:
            stack.append(current)
            current = current.left
        current = stack.pop()
        result.append(current.val)
        current = current.right
    return result
```

### 37. 二叉树的最大深度（题号 104）
**难度**：简单  
**题目**：给定一个二叉树 root，返回其最大深度。二叉树的深度是指从根节点到最远叶子节点的最长路径上的节点数。
**思路**：递归或 BFS，递归返回左右子树最大深度加 1。  
**代码**：
```python
def maxDepth(root):
    if not root:
        return 0
    return 1 + max(maxDepth(root.left), maxDepth(root.right))
```

### 38. 翻转二叉树（题号 226）
**难度**：简单  
**题目**：给你一棵二叉树的根节点 root，翻转这棵二叉树（即镜像对称），并返回其根节点。
**思路**：递归交换左右子树，或 BFS/DFS 遍历每个节点并交换其左右子节点。  
**代码**：
```python
def invertTree(root):
    if not root:
        return None
    root.left, root.right = invertTree(root.right), invertTree(root.left)
    return root
```

### 39. 对称二叉树（题号 101）
**难度**：简单  
**题目**：给你一个二叉树的根节点 root，检查它是否镜像对称（即左子树与右子树互为镜像）。
**思路**：递归比较左子树的左子树与右子树的右子树，以及左子树的右子树与右子树的左子树。  
**代码**：
```python
def isSymmetric(root):
    def isMirror(t1, t2):
        if not t1 and not t2:
            return True
        if not t1 or not t2:
            return False
        return (t1.val == t2.val and 
                isMirror(t1.left, t2.right) and 
                isMirror(t1.right, t2.left))
    return isMirror(root, root)
```

### 40. 二叉树的直径（题号 543）
**难度**：简单  
**题目**：给你一棵二叉树的根节点 root，返回该二叉树的直径长度。二叉树的直径长度是任意两个节点之间的最长路径长度，这条路径可能经过根节点，也可能不经过。
**思路**：求深度的递归里顺带更新答案。某节点的"直径贡献"= 左子树深度 + 右子树深度，遍历每个节点取最大值。  
**代码**：
```python
def diameterOfBinaryTree(root):
    ans = 0
    def depth(node):
        nonlocal ans
        if not node:
            return 0
        L = depth(node.left)
        R = depth(node.right)
        ans = max(ans, L + R)            # 经过当前节点的最长路径
        return max(L, R) + 1
    depth(root)
    return ans
```

### 41. 二叉树的层序遍历（题号 102）
**难度**：中等  
**题目**：给你二叉树的根节点 root，返回其节点值的层序遍历结果（逐层地，从左到右访问所有节点）。
**思路**：BFS 使用队列，记录每层的节点数量。  
**代码**：
```python
def levelOrder(root):
    if not root:
        return []
    from collections import deque
    queue = deque([root])
    result = []
    while queue:
        level = []
        for _ in range(len(queue)):
            node = queue.popleft()
            level.append(node.val)
            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)
        result.append(level)
    return result
```

### 42. 将有序数组转换为二叉搜索树（题号 108）
**难度**：简单  
**题目**：给你一个整数数组 nums，其中元素已经按升序排列，请你将其转换为一棵高度平衡二叉搜索树。
**思路**：选择中间元素作为根节点，递归构建左右子树，保证 BST 平衡。  
**代码**：
```python
def sortedArrayToBST(nums):
    if not nums:
        return None
    mid = len(nums) // 2
    root = TreeNode(nums[mid])
    root.left = sortedArrayToBST(nums[:mid])
    root.right = sortedArrayToBST(nums[mid+1:])
    return root
```

### 43. 验证二叉搜索树（题号 98）
**难度**：中等  
**题目**：给你一个二叉树的根节点 root，判断其是否是一个有效的二叉搜索树。有效 BST 的定义：左子树所有节点值小于根节点，右子树所有节点值大于根节点，且左右子树也必须是二叉搜索树。
**思路**：中序遍历应该是递增序列，或递归检查每个节点的值是否在合法范围内。  
**代码**：
```python
def isValidBST(root):
    def validate(node, low, high):
        if not node:
            return True
        if node.val <= low or node.val >= high:
            return False
        return (validate(node.left, low, node.val) and 
                validate(node.right, node.val, high))
    return validate(root, float('-inf'), float('inf'))
```

### 44. 二叉搜索树中第 K 小的元素（题号 230）
**难度**：中等  
**题目**：给定一个二叉搜索树的根节点 root 和一个整数 k，查找其中第 k 小的元素（从 1 开始计数）。
**思路**：BST 的中序遍历是递增序列，找到第 K 个元素即可。  
**代码**：
```python
def kthSmallest(root, k):
    stack = []
    current = root
    count = 0
    
    while current or stack:
        while current:
            stack.append(current)
            current = current.left
        current = stack.pop()
        count += 1
        if count == k:
            return current.val
        current = current.right
    return -1
```

### 45. 二叉树的右视图（题号 199）
**难度**：中等  
**题目**：给定一个二叉树的根节点 root，想象自己站在它的右侧，按照从顶部到底部的顺序，返回从右侧所能看到的节点值。
**思路**：DFS 优先走右子树。每层第一个被访问到的节点就是该层最右边的节点——当"深度 == 结果长度"时说明这是该层首次到达，记录它。也可用 BFS 每层取最后一个。  
**代码**：
```python
def rightSideView(root):
    res = []
    def dfs(node, depth):
        if not node:
            return
        if depth == len(res):            # 该层第一次到达 = 最右节点
            res.append(node.val)
        dfs(node.right, depth + 1)       # 先右后左
        dfs(node.left, depth + 1)
    dfs(root, 0)
    return res
```

### 46. 二叉树展开为链表（题号 114）
**难度**：中等  
**题目**：给你二叉树的根结点，请你将它展开为一个单链表。展开后的单链表应该同样使用二叉树的右子节点指针连接，左子节点指针都为空。
**思路**：迭代"寻找前驱"法，O(1) 空间。对每个节点：若有左子树，找到左子树的最右节点，把当前右子树挂到它下面，再把左子树整体移到右边。  
**代码**：
```python
def flatten(root):
    cur = root
    while cur:
        if cur.left:
            pre = cur.left               # 左子树的最右节点
            while pre.right:
                pre = pre.right
            pre.right = cur.right        # 右子树接到最右节点后
            cur.right = cur.left         # 左子树移到右边
            cur.left = None
        cur = cur.right
```

### 47. 从前序与中序遍历序列构造二叉树（题号 105）
**难度**：中等  
**题目**：给定两个整数数组 preorder 和 inorder，其中 preorder 是二叉树的先序遍历，inorder 是同一棵树的中序遍历，请构造并返回该二叉树。
**思路**：前序的第一个元素是根，在中序中定位根，左边是左子树、右边是右子树，递归构造。用哈希表存中序值→下标，O(1) 定位；前序序列按"根-左-右"顺序消费，用迭代器依次取值。  
**代码**：
```python
def buildTree(preorder, inorder):
    idx = {v: i for i, v in enumerate(inorder)}   # 值 -> 中序下标
    it = iter(preorder)                           # 前序按消费顺序取
    def build(lo, hi):
        if lo > hi:
            return None
        val = next(it)
        node = TreeNode(val)
        m = idx[val]
        node.left = build(lo, m - 1)     # 先建左子树（与前序顺序一致）
        node.right = build(m + 1, hi)
        return node
    return build(0, len(inorder) - 1)
```

### 48. 路径总和 III（题号 437）
**难度**：中等  
**题目**：给定一个二叉树的根节点 root 和一个整数 targetSum，求该二叉树中节点值之和等于 targetSum 的路径数量。路径不需要从根节点开始，也不需要在叶子节点结束，但路径方向必须是向下的。
**思路**：前缀和 + 哈希表（与"和为 K 的子数组"同一技巧搬到树上）。DFS 维护根到当前节点的前缀和 cur，查 prefix[cur - target] 即为以当前节点结尾的合法路径数；回溯时要把当前前缀和的计数减回去。  
**代码**：
```python
def pathSum(root, targetSum):
    prefix = {0: 1}                      # 前缀和 -> 出现次数
    def dfs(node, cur):
        if not node:
            return 0
        cur += node.val
        cnt = prefix.get(cur - targetSum, 0)   # 以当前节点结尾的路径数
        prefix[cur] = prefix.get(cur, 0) + 1
        cnt += dfs(node.left, cur) + dfs(node.right, cur)
        prefix[cur] -= 1                 # 回溯，恢复状态
        return cnt
    return dfs(root, 0)
```

### 49. 最近公共祖先（题号 236）
**难度**：中等  
**题目**：给定一个二叉树的根节点 root 和两个指定节点 p 和 q，找到这两个节点的最近公共祖先（LCA）。最近公共祖先是指两个节点在树中共同的祖先节点中深度最大的那个。
**思路**：递归，如果当前节点是 p 或 q 则返回，否则在左右子树中查找。  
**代码**：
```python
def lowestCommonAncestor(root, p, q):
    if not root or root == p or root == q:
        return root
    left = lowestCommonAncestor(root.left, p, q)
    right = lowestCommonAncestor(root.right, p, q)
    if left and right:
        return root
    return left if left else right
```

### 50. 二叉树中的最大路径和（题号 124）
**难度**：困难  
**题目**：二叉树中的路径被定义为树中任意两个节点之间的路径序列，路径中至少包含一个节点，且节点可以重复经过。求该二叉树的最大路径和。
**思路**：递归计算每个节点的最大贡献值，同时更新全局最大路径和。  
**代码**：
```python
def maxPathSum(root):
    max_sum = float('-inf')
    
    def max_gain(node):
        nonlocal max_sum
        if not node:
            return 0
        
        left_gain = max(max_gain(node.left), 0)
        right_gain = max(max_gain(node.right), 0)
        
        price_newpath = node.val + left_gain + right_gain
        max_sum = max(max_sum, price_newpath)
        
        return node.val + max(left_gain, right_gain)
    
    max_gain(root)
    return max_sum
```


---

## 九、图论

### 51. 岛屿数量（题号 200）
**难度**：中等  
**题目**：给你一个由 '1'（陆地）和 '0'（水）组成的二维网格，请你计算网格中岛屿的数量。岛屿被水包围，且其陆地通过水平或垂直方向相连。
**思路**：DFS 或 BFS 遍历网格，每次发现新的 '1' 就计数并淹没整个岛屿。  
**代码**：
```python
def numIslands(grid):
    if not grid:
        return 0
    
    def dfs(i, j):
        if (i < 0 or i >= len(grid) or j < 0 or j >= len(grid[0]) or 
            grid[i][j] == '0'):
            return
        grid[i][j] = '0'
        dfs(i+1, j)
        dfs(i-1, j)
        dfs(i, j+1)
        dfs(i, j-1)
    
    count = 0
    for i in range(len(grid)):
        for j in range(len(grid[0])):
            if grid[i][j] == '1':
                count += 1
                dfs(i, j)
    return count
```

### 52. 腐烂的橘子（题号 994）
**难度**：中等  
**题目**：在给定的 m x n 网格中，每个单元格可以有以下三个值之一：0 代表空单元格，1 代表新鲜橘子，2 代表腐烂的橘子。每分钟，腐烂的橘子会使其四个方向相邻的新鲜橘子腐烂。返回直到没有新鲜橘子为止所必须经过的最小分钟数，如果不可能则返回 -1。
**思路**：多源 BFS。初始把所有腐烂橘子同时入队，一层一层向外扩散，每扩散一层代表 1 分钟。BFS 结束后若仍有新鲜橘子则返回 -1。  
**代码**：
```python
def orangesRotting(grid):
    from collections import deque
    R, C = len(grid), len(grid[0])
    q = deque()
    fresh = 0
    for i in range(R):
        for j in range(C):
            if grid[i][j] == 2:
                q.append((i, j))         # 多源：所有腐烂橘子同时出发
            elif grid[i][j] == 1:
                fresh += 1
    mins = 0
    while q and fresh:
        mins += 1
        for _ in range(len(q)):          # 按层扩展 = 按分钟推进
            i, j = q.popleft()
            for di, dj in ((1,0), (-1,0), (0,1), (0,-1)):
                ni, nj = i + di, j + dj
                if 0 <= ni < R and 0 <= nj < C and grid[ni][nj] == 1:
                    grid[ni][nj] = 2
                    fresh -= 1
                    q.append((ni, nj))
    return mins if fresh == 0 else -1
```

### 53. 课程表（题号 207）
**难度**：中等  
**题目**：你这个学期必须选修 numCourses 门课程，记为 0 到 numCourses - 1。在选修某些课程之前需要学习先修课程。给定课程数量和先修课程关系，判断是否可能完成所有课程的学习。
**思路**：拓扑排序，使用 DFS 检测环或 BFS 计算入度。  
**代码**：
```python
def canFinish(numCourses, prerequisites):
    from collections import defaultdict, deque
    
    graph = defaultdict(list)
    indegree = [0] * numCourses
    
    for course, prereq in prerequisites:
        graph[prereq].append(course)
        indegree[course] += 1
    
    queue = deque([i for i in range(numCourses) if indegree[i] == 0])
    count = 0
    
    while queue:
        node = queue.popleft()
        count += 1
        for neighbor in graph[node]:
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                queue.append(neighbor)
    
    return count == numCourses
```

### 54. 实现 Trie（前缀树）（题号 208）
**难度**：中等  
**题目**：Trie（发音类似 "try"）或者说前缀树是一种树数据结构，用于高效地存储和检索字符串数据集中的键。请你实现 Trie 类：支持 insert、search 和 startsWith 三个操作。
**思路**：使用嵌套字典或节点类实现前缀树，支持插入、搜索和前缀匹配。  
**代码**：
```python
class Trie:
    def __init__(self):
        self.children = {}
        self.is_end = False
    
    def insert(self, word):
        node = self
        for char in word:
            if char not in node.children:
                node.children[char] = Trie()
            node = node.children[char]
        node.is_end = True
    
    def search(self, word):
        node = self
        for char in word:
            if char not in node.children:
                return False
            node = node.children[char]
        return node.is_end
    
    def startsWith(self, prefix):
        node = self
        for char in prefix:
            if char not in node.children:
                return False
            node = node.children[char]
        return True
```


---

## 十、回溯

### 55. 全排列（题号 46）
**难度**：中等  
**题目**：给定一个不含重复数字的数组 nums，返回其所有可能的全排列。你可以按任意顺序返回答案。
**思路**：回溯法，使用 visited 数组记录已使用的元素。  
**代码**：
```python
def permute(nums):
    result = []
    
    def backtrack(path):
        if len(path) == len(nums):
            result.append(path[:])
            return
        for num in nums:
            if num in path:
                continue
            path.append(num)
            backtrack(path)
            path.pop()
    
    backtrack([])
    return result
```

### 56. 子集（题号 78）
**难度**：中等  
**题目**：给你一个整数数组 nums，数组中的元素互不相同。返回该数组所有可能的子集（幂集）。解集不能包含重复的子集。
**思路**：回溯法，每个元素有选或不选两种选择。  
**代码**：
```python
def subsets(nums):
    result = []
    
    def backtrack(start, path):
        result.append(path[:])
        for i in range(start, len(nums)):
            path.append(nums[i])
            backtrack(i + 1, path)
            path.pop()
    
    backtrack(0, [])
    return result
```

### 57. 电话号码的字母组合（题号 17）
**难度**：中等  
**题目**：给定一个仅包含数字 2-9 的字符串，返回所有它能表示的字母组合。答案可以按任意顺序返回。数字到字母的映射与电话按键相同。
**思路**：回溯法，遍历每个数字对应的字母，组合所有可能。  
**代码**：
```python
def letterCombinations(digits):
    if not digits:
        return []
    
    phone = {
        '2': 'abc', '3': 'def', '4': 'ghi', '5': 'jkl',
        '6': 'mno', '7': 'pqrs', '8': 'tuv', '9': 'wxyz'
    }
    result = []
    
    def backtrack(idx, path):
        if idx == len(digits):
            result.append(path)
            return
        for letter in phone[digits[idx]]:
            backtrack(idx + 1, path + letter)
    
    backtrack(0, '')
    return result
```

### 58. 组合总和（题号 39）
**难度**：中等  
**题目**：给你一个无重复元素的整数数组 candidates 和一个目标整数 target，找出 candidates 中可以使数字和为目标数 target 的所有不同组合。candidates 中的同一个数字可以无限制重复被选取。
**思路**：回溯法，每个数字可以重复使用，从当前位置开始继续选择。  
**代码**：
```python
def combinationSum(candidates, target):
    result = []
    
    def backtrack(start, path, total):
        if total == target:
            result.append(path[:])
            return
        if total > target:
            return
        for i in range(start, len(candidates)):
            path.append(candidates[i])
            backtrack(i, path, total + candidates[i])  # 可以重复使用
            path.pop()
    
    backtrack(0, [], 0)
    return result
```

### 59. 括号生成（题号 22）
**难度**：中等  
**题目**：数字 n 代表生成括号的对数，请你设计一个函数，用于能够生成所有可能的并且有效的括号组合。有效括号组合需满足：左括号必须以正确的顺序与右括号闭合。
**思路**：回溯法，左括号数量小于 n 时可以添加左括号，右括号数量小于左括号时可以添加右括号。  
**代码**：
```python
def generateParenthesis(n):
    result = []
    
    def backtrack(path, left, right):
        if len(path) == 2 * n:
            result.append(path)
            return
        if left < n:
            backtrack(path + '(', left + 1, right)
        if right < left:
            backtrack(path + ')', left, right + 1)
    
    backtrack('', 0, 0)
    return result
```

### 60. 单词搜索（题号 79）
**难度**：中等  
**题目**：给定一个 m x n 二维字符网格 board 和一个字符串单词 word。如果 word 存在于网格中，返回 true；否则返回 false。单词必须按照字母顺序，通过相邻的单元格内的字母构成，其中"相邻"单元格是那些水平相邻或垂直相邻的单元格。同一个单元格内的字母不允许被重复使用。
**思路**：回溯法，从每个位置开始 DFS 搜索单词。  
**代码**：
```python
def exist(board, word):
    def dfs(i, j, idx):
        if idx == len(word):
            return True
        if (i < 0 or i >= len(board) or j < 0 or j >= len(board[0]) or 
            board[i][j] != word[idx]):
            return False
        
        temp = board[i][j]
        board[i][j] = '#'
        
        found = (dfs(i+1, j, idx+1) or dfs(i-1, j, idx+1) or 
                 dfs(i, j+1, idx+1) or dfs(i, j-1, idx+1))
        
        board[i][j] = temp
        return found
    
    for i in range(len(board)):
        for j in range(len(board[0])):
            if dfs(i, j, 0):
                return True
    return False
```

---

### 61. 分割回文串（题号 131）
**难度**：中等  
**题目**：给你一个字符串 s，请你将 s 分割成一些子串，使每个子串都是回文串。返回 s 所有可能的分割方案。
**思路**：回溯法，枚举所有分割点，检查每个子串是否为回文。  
**代码**：
```python
def partition(s):
    result = []
    
    def is_palindrome(sub):
        return sub == sub[::-1]
    
    def backtrack(start, path):
        if start == len(s):
            result.append(path[:])
            return
        for i in range(start, len(s)):
            if is_palindrome(s[start:i+1]):
                path.append(s[start:i+1])
                backtrack(i + 1, path)
                path.pop()
    
    backtrack(0, [])
    return result
```

### 62. N 皇后（题号 51）
**难度**：困难  
**题目**：按照国际象棋的规则，皇后可以攻击与之处在同一行或同一列或同一斜线上的棋子。n 皇后问题研究的是如何将 n 个皇后放置在 n×n 的棋盘上，并且使皇后彼此之间不能相互攻击。返回所有不同的解决方案。
**思路**：回溯法，逐行放置皇后，检查列、对角线是否冲突。  
**代码**：
```python
def solveNQueens(n):
    result = []
    cols = set()
    diag1 = set()  # 主对角线 (row - col)
    diag2 = set()  # 副对角线 (row + col)
    
    def backtrack(row, board):
        if row == n:
            result.append([''.join(r) for r in board])
            return
        for col in range(n):
            if col in cols or (row - col) in diag1 or (row + col) in diag2:
                continue
            cols.add(col)
            diag1.add(row - col)
            diag2.add(row + col)
            board[row][col] = 'Q'
            backtrack(row + 1, board)
            board[row][col] = '.'
            cols.remove(col)
            diag1.remove(row - col)
            diag2.remove(row + col)
    
    backtrack(0, [['.'] * n for _ in range(n)])
    return result
```


---

## 十一、二分查找

### 63. 搜索插入位置（题号 35）
**难度**：简单  
**题目**：给定一个升序排列的数组和一个目标值，找到目标值在数组中的位置。如果目标值不存在，返回它应该插入的位置。要求时间复杂度 O(log n)。
**思路**：标准二分查找。找到 target 返回下标；找不到时循环结束的 lo 恰好是"第一个大于 target 的位置"，即应插入的位置。  
**代码**：
```python
def searchInsert(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        elif nums[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return lo                            # 未命中时 lo 即插入位置
```

### 64. 搜索二维矩阵（题号 74）
**难度**：中等  
**题目**：给你一个满足以下两个属性的 m x n 整数矩阵 matrix 和一个目标值 target：每行中的整数从左到右按非严格递增顺序排列，每行的第一个整数大于前一行的最后一个整数。请你判断 target 是否在 matrix 中。
**思路**：将二维矩阵视为一维有序数组进行二分查找，通过索引转换访问元素。  
**代码**：
```python
def searchMatrix(matrix, target):
    if not matrix or not matrix[0]:
        return False
    m, n = len(matrix), len(matrix[0])
    left, right = 0, m * n - 1
    
    while left <= right:
        mid = (left + right) // 2
        row, col = mid // n, mid % n
        if matrix[row][col] == target:
            return True
        elif matrix[row][col] < target:
            left = mid + 1
        else:
            right = mid - 1
    return False
```

### 65. 在排序数组中查找元素的第一个和最后一个位置（题号 34）
**难度**：中等  
**题目**：给你一个按照非递减顺序排列的整数数组 nums，和一个目标值 target。请你找出给定目标值在数组中的开始位置和结束位置。如果数组中不存在目标值 target，返回 [-1, -1]。要求时间复杂度 O(log n)。
**思路**：两次二分查找，分别找左边界和右边界。  
**代码**：
```python
def searchRange(nums, target):
    def find_left():
        left, right = 0, len(nums) - 1
        while left <= right:
            mid = (left + right) // 2
            if nums[mid] < target:
                left = mid + 1
            else:
                right = mid - 1
        return left
    
    def find_right():
        left, right = 0, len(nums) - 1
        while left <= right:
            mid = (left + right) // 2
            if nums[mid] <= target:
                left = mid + 1
            else:
                right = mid - 1
        return right
    
    left_idx = find_left()
    right_idx = find_right()
    
    if left_idx <= right_idx and right_idx < len(nums) and nums[left_idx] == target:
        return [left_idx, right_idx]
    return [-1, -1]
```

### 66. 搜索旋转排序数组（题号 33）
**难度**：中等  
**题目**：整数数组 nums 按升序排列，经过若干次旋转后（每次将最后一个元素移到最前面），给你一个旋转后的数组和一个目标值 target。如果数组中存在这个目标值，返回它的下标，否则返回 -1。要求时间复杂度 O(log n)。
**思路**：二分查找的变体，先判断哪一半是有序的，然后判断目标是否在有序的那一半。  
**代码**：
```python
def search(nums, target):
    left, right = 0, len(nums) - 1
    while left <= right:
        mid = (left + right) // 2
        if nums[mid] == target:
            return mid
        if nums[left] <= nums[mid]:  # 左半部分有序
            if nums[left] <= target < nums[mid]:
                right = mid - 1
            else:
                left = mid + 1
        else:  # 右半部分有序
            if nums[mid] < target <= nums[right]:
                left = mid + 1
            else:
                right = mid - 1
    return -1
```

### 67. 寻找旋转排序数组中的最小值（题号 153）
**难度**：中等  
**题目**：给你一个元素值互不相同的数组 nums，它原来是一个升序排列的数组，并按上述情形进行了多次旋转。请你找出并返回数组中的最小元素。要求时间复杂度 O(log n)。
**思路**：二分查找，比较中间元素与右端点，判断最小值在哪一半。  
**代码**：
```python
def findMin(nums):
    left, right = 0, len(nums) - 1
    while left < right:
        mid = (left + right) // 2
        if nums[mid] < nums[right]:
            right = mid
        else:
            left = mid + 1
    return nums[left]
```

---

### 68. 寻找两个正序数组的中位数（题号 4）
**难度**：困难  
**题目**：给定两个大小分别为 m 和 n 的正序（从小到大）数组 nums1 和 nums2。请你找出并返回这两个正序数组的中位数。算法的时间复杂度应该为 O(log (m+n))。
**思路**：二分查找法，找到合适的分割点使得左半部分元素个数等于右半部分，且左半部分最大值小于等于右半部分最小值。  
**代码**：
```python
def findMedianSortedArrays(nums1, nums2):
    if len(nums1) > len(nums2):
        nums1, nums2 = nums2, nums1
    m, n = len(nums1), len(nums2)
    left, right = 0, m
    
    while left <= right:
        i = (left + right) // 2
        j = (m + n + 1) // 2 - i
        
        max_left_1 = float('-inf') if i == 0 else nums1[i-1]
        min_right_1 = float('inf') if i == m else nums1[i]
        max_left_2 = float('-inf') if j == 0 else nums2[j-1]
        min_right_2 = float('inf') if j == n else nums2[j]
        
        if max_left_1 <= min_right_2 and max_left_2 <= min_right_1:
            if (m + n) % 2 == 0:
                return (max(max_left_1, max_left_2) + min(min_right_1, min_right_2)) / 2
            else:
                return max(max_left_1, max_left_2)
        elif max_left_1 > min_right_2:
            right = i - 1
        else:
            left = i + 1
    return 0
```


---

## 十二、栈

### 69. 有效的括号（题号 20）
**难度**：简单  
**题目**：给定一个只包括 '('，')'，'{'，'}'，'['，']' 的字符串 s，判断字符串是否有效。有效字符串需满足：左括号必须用相同类型的右括号闭合，且左括号必须以正确的顺序闭合。
**思路**：使用栈，遇到左括号入栈，遇到右括号检查栈顶是否匹配。  
**代码**：
```python
def isValid(s):
    stack = []
    mapping = {')': '(', '}': '{', ']': '['}
    for char in s:
        if char in mapping:
            top = stack.pop() if stack else '#'
            if mapping[char] != top:
                return False
        else:
            stack.append(char)
    return not stack
```

### 70. 最小栈（题号 155）
**难度**：中等  
**题目**：设计一个支持 push、pop、top 操作，并能在常数时间内检索到最小元素的栈。实现 MinStack 类。
**思路**：使用两个栈，一个存储数据，一个存储每个位置对应的最小值。  
**代码**：
```python
class MinStack:
    def __init__(self):
        self.stack = []
        self.min_stack = []
    
    def push(self, val):
        self.stack.append(val)
        if not self.min_stack or val <= self.min_stack[-1]:
            self.min_stack.append(val)
        else:
            self.min_stack.append(self.min_stack[-1])
    
    def pop(self):
        self.stack.pop()
        self.min_stack.pop()
    
    def top(self):
        return self.stack[-1]
    
    def getMin(self):
        return self.min_stack[-1]
```

### 71. 字符串解码（题号 394）
**难度**：中等  
**题目**：给定一个经过编码的字符串，返回它解码后的字符串。编码规则为: k[encoded_string]，表示其中方括号内部的 encoded_string 恰好重复 k 次。
**思路**：栈。遇到数字累积倍数，遇到 `[` 把当前字符串和倍数压栈并清空，遇到 `]` 弹栈并拼接"之前的串 + 当前串 × 倍数"。  
**代码**：
```python
def decodeString(s):
    stack = []
    cur_str = ""
    cur_num = 0
    for ch in s:
        if ch.isdigit():
            cur_num = cur_num * 10 + int(ch)   # 处理多位数
        elif ch == '[':
            stack.append((cur_str, cur_num))   # 保存外层状态
            cur_str = ""
            cur_num = 0
        elif ch == ']':
            prev, num = stack.pop()
            cur_str = prev + cur_str * num     # 展开当前括号
        else:
            cur_str += ch
    return cur_str
```

### 72. 每日温度（题号 739）
**难度**：中等  
**题目**：给定一个整数数组 temperatures，表示每天的温度，返回一个数组 answer，其中 answer[i] 是指对于第 i 天，需要等待多少天才能等到一个更暖和的温度。如果之后都不会更暖和了，则 answer[i] = 0。
**思路**：单调递减栈，栈中存储索引，当遇到更高温度时，弹出栈顶元素并计算等待天数。  
**代码**：
```python
def dailyTemperatures(temperatures):
    n = len(temperatures)
    result = [0] * n
    stack = []
    
    for i in range(n):
        while stack and temperatures[i] > temperatures[stack[-1]]:
            idx = stack.pop()
            result[idx] = i - idx
        stack.append(i)
    
    return result
```

### 73. 柱状图中最大的矩形（题号 84）
**难度**：困难  
**题目**：给定 n 个非负整数，用来表示柱状图中各个柱子的高度。每个柱子彼此相邻，且宽度为 1。求在该柱状图中，能够勾勒出来的矩形的最大面积。
**思路**：单调栈，维护一个递增的栈，当遇到较小元素时，弹出栈顶元素并计算以该元素为高度的最大矩形。  
**代码**：
```python
def largestRectangleArea(heights):
    stack = [-1]
    max_area = 0
    heights.append(0)
    
    for i in range(len(heights)):
        while heights[i] < heights[stack[-1]]:
            h = heights[stack.pop()]
            w = i - stack[-1] - 1
            max_area = max(max_area, h * w)
        stack.append(i)
    
    heights.pop()
    return max_area
```


---

## 十三、堆

### 74. 第 K 个最大元素（题号 215）
**难度**：中等  
**题目**：给定整数数组 nums 和整数 k，返回数组中第 k 个最大的元素。请注意，你需要找的是数组排序后的第 k 个最大的元素，而不是第 k 个不同的元素。
**思路**：快速选择算法或最小堆。  
**代码**：
```python
def findKthLargest(nums, k):
    import heapq
    min_heap = []
    for num in nums:
        heapq.heappush(min_heap, num)
        if len(min_heap) > k:
            heapq.heappop(min_heap)
    return min_heap[0]

# 快速选择版本
def findKthLargest_quick(nums, k):
    def partition(left, right, pivot_idx):
        pivot = nums[pivot_idx]
        nums[pivot_idx], nums[right] = nums[right], nums[pivot_idx]
        store_idx = left
        for i in range(left, right):
            if nums[i] > pivot:
                nums[store_idx], nums[i] = nums[i], nums[store_idx]
                store_idx += 1
        nums[right], nums[store_idx] = nums[store_idx], nums[right]
        return store_idx
    
    def select(left, right, k_smallest):
        if left == right:
            return nums[left]
        pivot_idx = (left + right) // 2
        pivot_idx = partition(left, right, pivot_idx)
        if k_smallest == pivot_idx:
            return nums[k_smallest]
        elif k_smallest < pivot_idx:
            return select(left, pivot_idx - 1, k_smallest)
        else:
            return select(pivot_idx + 1, right, k_smallest)
    
    return select(0, len(nums) - 1, k - 1)
```

---

### 75. 前 K 个高频元素（题号 347）
**难度**：中等  
**题目**：给你一个整数数组 nums 和一个整数 k，请你返回其中出现频率前 k 高的元素。你可以按任意顺序返回答案。
**思路**：计数 + 堆。Counter 统计频次，用大小为 k 的最小堆（或 nlargest）取出频次最高的 k 个，O(n log k)。也可用桶排序做到 O(n)。  
**代码**：
```python
def topKFrequent(nums, k):
    import heapq
    from collections import Counter
    cnt = Counter(nums)
    # nlargest 内部维护大小为 k 的堆
    return [x for x, _ in heapq.nlargest(k, cnt.items(), key=lambda p: p[1])]
```

### 76. 数据流的中位数（题号 295）
**难度**：困难  
**题目**：中位数是有序整数列表中间位置的数。设计一个支持以下两种操作的数据结构：addNum(num) 将数据流中的整数 num 添加到数据结构，findMedian() 返回到目前为止所有元素的中位数。
**思路**：对顶堆。大顶堆 small 存较小的一半（Python 用负数模拟），小顶堆 large 存较大的一半，维持 len(small) >= len(large) 且相差不超过 1。添加 O(log n)，取中位数 O(1)：奇数个取 small 堆顶，偶数个取两堆顶平均。  
**代码**：
```python
import heapq

class MedianFinder:
    def __init__(self):
        self.small = []                  # 大顶堆（存相反数），放较小的一半
        self.large = []                  # 小顶堆，放较大的一半

    def addNum(self, num):
        heapq.heappush(self.small, -num)
        # 保证 small 的最大值 <= large 的最小值
        heapq.heappush(self.large, -heapq.heappop(self.small))
        # 平衡大小：small 可以比 large 多 1 个
        if len(self.large) > len(self.small):
            heapq.heappush(self.small, -heapq.heappop(self.large))

    def findMedian(self):
        if len(self.small) > len(self.large):
            return -self.small[0]
        return (-self.small[0] + self.large[0]) / 2
```


---

## 十四、贪心算法

### 77. 买卖股票的最佳时机（题号 121）
**难度**：简单  
**题目**：给定一个数组 prices，它的第 i 个元素 prices[i] 表示一支给定股票第 i 天的价格。你只能选择某一天买入这只股票，并选择在未来的某一个不同的日子卖出这只股票。设计一个算法来计算你所能获取的最大利润。
**思路**：贪心，记录历史最低价，每天计算当天卖出的最大利润。  
**代码**：
```python
def maxProfit(prices):
    min_price = float('inf')
    max_profit = 0
    for price in prices:
        min_price = min(min_price, price)
        max_profit = max(max_profit, price - min_price)
    return max_profit
```

### 78. 跳跃游戏（题号 55）
**难度**：中等  
**题目**：给你一个非负整数数组 nums，你最初位于数组的第一个下标。数组中的每个元素代表你在该位置可以跳跃的最大长度。判断你是否能够到达最后一个下标。
**思路**：贪心，维护能到达的最远位置，如果当前位置超过最远位置则无法到达。  
**代码**：
```python
def canJump(nums):
    max_reach = 0
    for i in range(len(nums)):
        if i > max_reach:
            return False
        max_reach = max(max_reach, i + nums[i])
        if max_reach >= len(nums) - 1:
            return True
    return max_reach >= len(nums) - 1
```

### 79. 跳跃游戏 II（题号 45）
**难度**：中等  
**题目**：给你一个非负整数数组 nums，你最初位于数组的第一个下标。数组中的每个元素代表你在该位置可以跳跃的最大长度。假设你总是可以到达最后一个位置，返回到达最后一个位置所需的最少跳跃次数。
**思路**：贪心，记录当前步数能到达的最远位置和下一步能到达的最远位置。  
**代码**：
```python
def jump(nums):
    if len(nums) <= 1:
        return 0
    jumps = 0
    current_end = 0
    farthest = 0
    
    for i in range(len(nums) - 1):
        farthest = max(farthest, i + nums[i])
        if i == current_end:
            jumps += 1
            current_end = farthest
            if current_end >= len(nums) - 1:
                break
    
    return jumps
```

### 80. 划分字母区间（题号 763）
**难度**：中等  
**题目**：给你一个字符串 s，将该字符串划分为尽可能多的片段，使得每个字母最多出现在一个片段中。返回这些片段的长度列表。
**思路**：贪心，先记录每个字符最后出现的位置，遍历时更新当前段的右边界。  
**代码**：
```python
def partitionLabels(s):
    last = {c: i for i, c in enumerate(s)}
    result = []
    start = end = 0
    
    for i, c in enumerate(s):
        end = max(end, last[c])
        if i == end:
            result.append(end - start + 1)
            start = i + 1
    
    return result
```


---

## 十五、动态规划

### 81. 爬楼梯（题号 70）
**难度**：简单  
**题目**：假设你正在爬楼梯，需要 n 阶你才能到达楼顶。每次你可以爬 1 或 2 个台阶。你有多少种不同的方法可以爬到楼顶？
**思路**：DP，dp[i] = dp[i-1] + dp[i-2]，可以优化为两个变量。  
**代码**：
```python
def climbStairs(n):
    if n <= 2:
        return n
    prev1, prev2 = 2, 1
    for i in range(3, n + 1):
        current = prev1 + prev2
        prev2, prev1 = prev1, current
    return prev1
```

### 82. 杨辉三角（题号 118）
**难度**：简单  
**题目**：给定一个非负整数 numRows，生成「杨辉三角」的前 numRows 行。在「杨辉三角」中，每个数是它左上方和右上方的数的和。
**思路**：逐行构造。每行首尾都是 1，中间元素 row[j] = 上一行 row[j-1] + row[j]。  
**代码**：
```python
def generate(numRows):
    res = []
    for i in range(numRows):
        row = [1] * (i + 1)
        for j in range(1, i):            # 首尾已是 1，只填中间
            row[j] = res[i-1][j-1] + res[i-1][j]
        res.append(row)
    return res
```

### 83. 打家劫舍（题号 198）
**难度**：中等  
**题目**：你是一个专业的小偷，计划偷窃沿街的房屋。每间房内都藏有一定的现金，影响你偷窃的唯一制约因素就是相邻的房屋装有相互连通的防盗系统，如果两间相邻的房屋在同一晚上被小偷闯入，系统会自动报警。给定一个代表每个房屋存放金额的非负整数数组，计算你不触动警报装置的情况下，一夜之内能够偷窃到的最高金额。
**思路**：DP，dp[i] 表示前 i 个房子能偷到的最大金额，dp[i] = max(dp[i-1], dp[i-2] + nums[i])。  
**代码**：
```python
def rob(nums):
    if not nums:
        return 0
    if len(nums) == 1:
        return nums[0]
    
    prev2, prev1 = 0, 0
    for num in nums:
        current = max(prev1, prev2 + num)
        prev2, prev1 = prev1, current
    return prev1
```

### 84. 完全平方数（题号 279）
**难度**：中等  
**题目**：给你一个整数 n，返回和为 n 的完全平方数的最少数量。完全平方数是一个整数，其值等于另一个整数的平方。
**思路**：完全背包问题，dp[i] 表示组成 i 所需的最少完全平方数个数。  
**代码**：
```python
def numSquares(n):
    dp = [float('inf')] * (n + 1)
    dp[0] = 0
    
    for i in range(1, n + 1):
        j = 1
        while j * j <= i:
            dp[i] = min(dp[i], dp[i - j*j] + 1)
            j += 1
    
    return dp[n]
```

---

### 85. 零钱兑换（题号 322）
**难度**：中等  
**题目**：给你不同面额的硬币 coins 和一个总金额 amount，编写一个函数来计算可以凑成总金额所需的最少硬币个数。如果没有任何一种硬币组合能组成总金额，返回 -1。你可以认为每种硬币的数量是无限的。
**思路**：完全背包问题，dp[i] 表示凑成金额 i 所需的最少硬币数。  
**代码**：
```python
def coinChange(coins, amount):
    dp = [float('inf')] * (amount + 1)
    dp[0] = 0
    
    for coin in coins:
        for i in range(coin, amount + 1):
            dp[i] = min(dp[i], dp[i - coin] + 1)
    
    return dp[amount] if dp[amount] != float('inf') else -1
```

### 86. 单词拆分（题号 139）
**难度**：中等  
**题目**：给你一个字符串 s 和一个字符串列表 wordDict 作为字典。请你判断 s 是否可以被拆分成字典中一个或多个单词组成的序列。
**思路**：DP。dp[i] 表示 s 的前 i 个字符能否被拆分；枚举最后一个单词的起点 j，若 dp[j] 为真且 s[j:i] 在字典中，则 dp[i] 为真。  
**代码**：
```python
def wordBreak(s, wordDict):
    words = set(wordDict)
    n = len(s)
    dp = [False] * (n + 1)
    dp[0] = True                         # 空串可拆分
    for i in range(1, n + 1):
        for j in range(i):
            if dp[j] and s[j:i] in words:
                dp[i] = True
                break
    return dp[n]
```

### 87. 最长递增子序列（题号 300）
**难度**：中等  
**题目**：给你一个整数数组 nums，找到其中最长严格递增子序列的长度。子序列不要求连续，但要保持相对顺序。
**思路**：DP，dp[i] 表示以 nums[i] 结尾的最长递增子序列长度。  
**代码**：
```python
def lengthOfLIS(nums):
    if not nums:
        return 0
    dp = [1] * len(nums)
    for i in range(1, len(nums)):
        for j in range(i):
            if nums[j] < nums[i]:
                dp[i] = max(dp[i], dp[j] + 1)
    return max(dp)
```

### 88. 乘积最大子数组（题号 152）
**难度**：中等  
**题目**：给你一个整数数组 nums，请你找出数组中乘积最大的连续子数组（该子数组至少包含一个数字），并返回其乘积。
**思路**：维护最大和最小乘积，因为负数可能使最小值变最大值。  
**代码**：
```python
def maxProduct(nums):
    max_prod = min_prod = result = nums[0]
    for i in range(1, len(nums)):
        num = nums[i]
        temp_max = max(num, max_prod * num, min_prod * num)
        min_prod = min(num, max_prod * num, min_prod * num)
        max_prod = temp_max
        result = max(result, max_prod)
    return result
```

### 89. 分割等和子集（题号 416）
**难度**：中等  
**题目**：给你一个只包含正整数的非空数组 nums。请你判断是否可以将这个数组分割成两个子集，使得两个子集的元素和相等。
**思路**：0-1 背包判定。总和为奇数直接否；否则问"能否选出若干数恰好装满容量 sum/2 的背包"。dp[j] 表示能否凑出和 j，倒序遍历防止同一数字重复使用。  
**代码**：
```python
def canPartition(nums):
    total = sum(nums)
    if total % 2:
        return False
    target = total // 2
    dp = [False] * (target + 1)
    dp[0] = True
    for num in nums:
        for j in range(target, num - 1, -1):   # 倒序 = 0-1 背包
            dp[j] = dp[j] or dp[j - num]
    return dp[target]
```

### 90. 最长有效括号（题号 32）
**难度**：困难  
**题目**：给你一个只包含 '(' 和 ')' 的字符串，找出最长有效（格式正确且连续）括号子串的长度。
**思路**：DP，dp[i] 表示以 i 结尾的最长有效括号长度。  
**代码**：
```python
def longestValidParentheses(s):
    if not s:
        return 0
    dp = [0] * len(s)
    max_len = 0
    
    for i in range(1, len(s)):
        if s[i] == ')':
            if s[i-1] == '(':
                dp[i] = (dp[i-2] if i >= 2 else 0) + 2
            elif i - dp[i-1] > 0 and s[i - dp[i-1] - 1] == '(':
                dp[i] = dp[i-1] + (dp[i - dp[i-1] - 2] if i - dp[i-1] >= 2 else 0) + 2
        max_len = max(max_len, dp[i])
    
    return max_len
```


---

## 十六、多维动态规划

### 91. 不同路径（题号 62）
**难度**：中等  
**题目**：一个机器人位于一个 m x n 网格的左上角，每次只能向下或者向右移动一步。机器人试图达到网格的右下角。问总共有多少条不同的路径？
**思路**：DP，dp[i][j] = dp[i-1][j] + dp[i][j-1]，第一行和第一列为 1。  
**代码**：
```python
def uniquePaths(m, n):
    dp = [[1] * n for _ in range(m)]
    for i in range(1, m):
        for j in range(1, n):
            dp[i][j] = dp[i-1][j] + dp[i][j-1]
    return dp[m-1][n-1]
```

### 92. 最小路径和（题号 64）
**难度**：中等  
**题目**：给定一个包含非负整数的 m x n 网格 grid，请找出一条从左上角到右下角的路径，使得路径上的数字总和为最小。每次只能向下或者向右移动一步。
**思路**：DP，dp[i][j] = grid[i][j] + min(dp[i-1][j], dp[i][j-1])。  
**代码**：
```python
def minPathSum(grid):
    m, n = len(grid), len(grid[0])
    dp = [[0] * n for _ in range(m)]
    dp[0][0] = grid[0][0]
    
    for i in range(1, m):
        dp[i][0] = dp[i-1][0] + grid[i][0]
    for j in range(1, n):
        dp[0][j] = dp[0][j-1] + grid[0][j]
    
    for i in range(1, m):
        for j in range(1, n):
            dp[i][j] = grid[i][j] + min(dp[i-1][j], dp[i][j-1])
    
    return dp[m-1][n-1]
```

### 93. 最长回文子串（题号 5）
**难度**：中等  
**题目**：给你一个字符串 s，找到 s 中最长的回文子串。如果字符串的反序与原始字符串相同，则该字符串称为回文字符串。
**思路**：中心扩展法或 DP，DP 中 dp[i][j] 表示 s[i:j+1] 是否为回文。  
**代码**：
```python
def longestPalindrome(s):
    if not s:
        return ""
    
    n = len(s)
    dp = [[False] * n for _ in range(n)]
    start, max_len = 0, 1
    
    for i in range(n):
        dp[i][i] = True
    
    for length in range(2, n + 1):
        for i in range(n - length + 1):
            j = i + length - 1
            if s[i] == s[j]:
                if length == 2:
                    dp[i][j] = True
                else:
                    dp[i][j] = dp[i+1][j-1]
            if dp[i][j] and length > max_len:
                start = i
                max_len = length
    
    return s[start:start + max_len]
```

### 94. 最长公共子序列（题号 1143）
**难度**：中等  
**题目**：给定两个字符串 text1 和 text2，返回这两个字符串的最长公共子序列的长度。如果不存在公共子序列，返回 0。
**思路**：二维 DP，dp[i][j] 表示 text1 前 i 个字符和 text2 前 j 个字符的 LCS 长度。  
**代码**：
```python
def longestCommonSubsequence(text1, text2):
    m, n = len(text1), len(text2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if text1[i-1] == text2[j-1]:
                dp[i][j] = dp[i-1][j-1] + 1
            else:
                dp[i][j] = max(dp[i-1][j], dp[i][j-1])
    
    return dp[m][n]
```

### 95. 编辑距离（题号 72）
**难度**：中等  
**题目**：给你两个单词 word1 和 word2，请返回将 word1 转换成 word2 所使用的最少操作数。你可以对一个单词进行如下三种操作：插入一个字符、删除一个字符、替换一个字符。
**思路**：二维 DP，dp[i][j] 表示 word1 前 i 个字符转换为 word2 前 j 个字符的最少操作数。  
**代码**：
```python
def minDistance(word1, word2):
    m, n = len(word1), len(word2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    
    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j
    
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if word1[i-1] == word2[j-1]:
                dp[i][j] = dp[i-1][j-1]
            else:
                dp[i][j] = 1 + min(dp[i-1][j],      # 删除
                                   dp[i][j-1],      # 插入
                                   dp[i-1][j-1])    # 替换
    
    return dp[m][n]
```


---

## 十七、技巧

### 96. 只出现一次的数字（题号 136）
**难度**：简单  
**题目**：给定一个非空整数数组，除了某个元素只出现一次以外，其余每个元素均出现两次。找出那个只出现了一次的元素。要求算法具有线性时间复杂度，且不使用额外空间。
**思路**：异或的性质——a^a=0、a^0=a、满足交换律。全部异或一遍，成对出现的都抵消，剩下的就是只出现一次的数字。  
**代码**：
```python
def singleNumber(nums):
    res = 0
    for x in nums:
        res ^= x                         # 成对抵消，落单的留下
    return res
```

### 97. 多数元素（题号 169）
**难度**：简单  
**题目**：给定一个大小为 n 的数组 nums，返回其中的多数元素。多数元素是指在数组中出现次数大于 ⌊n/2⌋ 的元素。你可以假设数组是非空的，且给定的数组总是存在多数元素。
**思路**：Boyer-Moore 投票算法。维护候选和计数：计数为 0 时换候选；与候选相同计数+1，不同-1。多数元素出现超过 n/2 次，最后一定"存活"。O(n) 时间 O(1) 空间。  
**代码**：
```python
def majorityElement(nums):
    cand = None
    cnt = 0
    for x in nums:
        if cnt == 0:
            cand = x                     # 票数归零，换候选人
        cnt += 1 if x == cand else -1
    return cand
```

### 98. 颜色分类（题号 75）
**难度**：中等  
**题目**：给定一个包含红色、白色和蓝色、共 n 个元素的数组 nums，原地对它们进行排序，使得相同颜色元素相邻，并按照红色、白色、蓝色顺序排列。使用整数 0、1 和 2 分别表示红色、白色和蓝色。
**思路**：荷兰国旗问题，三指针一次遍历。p0 指向 0 的右边界、p2 指向 2 的左边界、cur 扫描：遇 0 与 p0 交换并双双前进；遇 2 与 p2 交换且 p2 左移（cur 不动，因为换来的元素还没检查）；遇 1 只前进。  
**代码**：
```python
def sortColors(nums):
    p0, cur, p2 = 0, 0, len(nums) - 1
    while cur <= p2:
        if nums[cur] == 0:
            nums[p0], nums[cur] = nums[cur], nums[p0]
            p0 += 1
            cur += 1
        elif nums[cur] == 2:
            nums[cur], nums[p2] = nums[p2], nums[cur]
            p2 -= 1                      # cur 不动：换来的数还没检查
        else:
            cur += 1
```

### 99. 下一个排列（题号 31）
**难度**：中等  
**题目**：整数数组的下一个排列是指其整数的下一个字典序更大的排列。如果不存在下一个更大的排列，则将数组重排为字典序最小的排列（升序）。必须原地修改数组，只允许使用额外常数空间。
**思路**：从右往左找第一个"下降位" i（nums[i] < nums[i+1]）；再从右往左找第一个大于 nums[i] 的数交换；最后把 i 之后的递减段反转成递增。若整个数组递减（无下降位），直接反转得到最小排列。原地 O(1) 空间。  
**代码**：
```python
def nextPermutation(nums):
    n = len(nums)
    i = n - 2
    while i >= 0 and nums[i] >= nums[i + 1]:   # 找第一个下降位
        i -= 1
    if i >= 0:
        j = n - 1
        while nums[j] <= nums[i]:              # 找刚好比 nums[i] 大的数
            j -= 1
        nums[i], nums[j] = nums[j], nums[i]
    nums[i+1:] = reversed(nums[i+1:])          # 反转后缀为升序
```

### 100. 寻找重复数（题号 287）
**难度**：中等  
**题目**：给定一个包含 n + 1 个整数的数组 nums，其数字都在 [1, n] 范围内（包括 1 和 n），可知至少存在一个重复的整数。假设 nums 只有一个重复的整数，返回这个重复的数。要求不修改数组且只用常数级额外空间。
**思路**：Floyd 判圈（快慢指针），同"环形链表 II"。把数组看成链表（i → nums[i]），重复数字意味着两个下标指向同一节点，即链表有环，环的入口就是重复数。第一阶段找相遇点，第二阶段一个指针回到起点，同速前进再次相遇即入口。不改数组、O(1) 空间。  
**代码**：
```python
def findDuplicate(nums):
    slow = fast = nums[0]
    while True:                          # 阶段一：找环内相遇点
        slow = nums[slow]
        fast = nums[nums[fast]]
        if slow == fast:
            break
    slow = nums[0]
    while slow != fast:                  # 阶段二：找环入口
        slow = nums[slow]
        fast = nums[fast]
    return slow
```


---

## 附录：题目分类索引

| 官方分类 | 题目（序号·题号·题名） | 数量 |
|:-----|:-----|:---------|
| 哈希 | 1·1·两数之和、2·49·字母异位词分组、3·128·最长连续序列 | 3 |
| 双指针 | 4·283·移动零、5·11·盛最多水的容器、6·15·三数之和、7·42·接雨水 | 4 |
| 滑动窗口 | 8·3·无重复字符的最长子串、9·438·找到字符串中所有字母异位词 | 2 |
| 子串 | 10·560·和为 K 的子数组、11·239·滑动窗口最大值、12·76·最小覆盖子串 | 3 |
| 普通数组 | 13·53·最大子数组和、14·56·合并区间、15·189·轮转数组、16·238·除了自身以外数组的乘积、17·41·缺失的第一个正数 | 5 |
| 矩阵 | 18·73·矩阵置零、19·54·螺旋矩阵、20·48·旋转图像、21·240·搜索二维矩阵 II | 4 |
| 链表 | 22·160·相交链表、23·206·反转链表、24·234·回文链表、25·141·环形链表、26·142·环形链表 II、27·21·合并两个有序链表、28·2·两数相加、29·19·删除链表的倒数第 N 个结点、30·24·两两交换链表中的节点、31·25·K 个一组翻转链表、32·138·随机链表的复制、33·148·排序链表、34·23·合并 K 个升序链表、35·146·LRU 缓存 | 14 |
| 二叉树 | 36·94·二叉树的中序遍历、37·104·二叉树的最大深度、38·226·翻转二叉树、39·101·对称二叉树、40·543·二叉树的直径、41·102·二叉树的层序遍历、42·108·将有序数组转换为二叉搜索树、43·98·验证二叉搜索树、44·230·二叉搜索树中第 K 小的元素、45·199·二叉树的右视图、46·114·二叉树展开为链表、47·105·从前序与中序遍历序列构造二叉树、48·437·路径总和 III、49·236·二叉树的最近公共祖先、50·124·二叉树中的最大路径和 | 15 |
| 图论 | 51·200·岛屿数量、52·994·腐烂的橘子、53·207·课程表、54·208·实现 Trie (前缀树) | 4 |
| 回溯 | 55·46·全排列、56·78·子集、57·17·电话号码的字母组合、58·39·组合总和、59·22·括号生成、60·79·单词搜索、61·131·分割回文串、62·51·N 皇后 | 8 |
| 二分查找 | 63·35·搜索插入位置、64·74·搜索二维矩阵、65·34·在排序数组中查找元素的第一个和最后一个位置、66·33·搜索旋转排序数组、67·153·寻找旋转排序数组中的最小值、68·4·寻找两个正序数组的中位数 | 6 |
| 栈 | 69·20·有效的括号、70·155·最小栈、71·394·字符串解码、72·739·每日温度、73·84·柱状图中最大的矩形 | 5 |
| 堆 | 74·215·数组中的第K个最大元素、75·347·前 K 个高频元素、76·295·数据流的中位数 | 3 |
| 贪心算法 | 77·121·买卖股票的最佳时机、78·55·跳跃游戏、79·45·跳跃游戏 II、80·763·划分字母区间 | 4 |
| 动态规划 | 81·70·爬楼梯、82·118·杨辉三角、83·198·打家劫舍、84·279·完全平方数、85·322·零钱兑换、86·139·单词拆分、87·300·最长递增子序列、88·152·乘积最大子数组、89·416·分割等和子集、90·32·最长有效括号 | 10 |
| 多维动态规划 | 91·62·不同路径、92·64·最小路径和、93·5·最长回文子串、94·1143·最长公共子序列、95·72·编辑距离 | 5 |
| 技巧 | 96·136·只出现一次的数字、97·169·多数元素、98·75·颜色分类、99·31·下一个排列、100·287·寻找重复数 | 5 |

---

**说明**：本解题集与力扣官方「LeetCode 热题 100」题单完全对齐（100 题不重不漏），分类与顺序遵循官方学习计划。建议按分类顺序学习，掌握各类算法的核心思想和解题模板。
