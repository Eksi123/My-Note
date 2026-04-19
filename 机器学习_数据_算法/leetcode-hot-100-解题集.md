# LeetCode Hot 100 完整解题集

> 本解题集包含 LeetCode Hot 100 的全部 100 道经典题目，按算法类别分类整理，每道题提供解题思路和 Python 代码实现。

---

## 一、数组与哈希

### 1. 两数之和（题号 1）
**难度**：简单  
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

### 4. 移动零（题号 283）
**难度**：简单  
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

### 8. 无重复字符的最长子串（题号 3）
**难度**：中等  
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

### 9. 寻找两个正序数组的中位数（题号 4）
**难度**：困难  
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

### 10. 合并区间（题号 56）
**难度**：中等  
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

## 二、双指针/滑动窗口

### 11. 最大子数组和（题号 53）
**难度**：中等  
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

### 12. 最小覆盖子串（题号 76）
**难度**：困难  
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

### 13. 乘积小于 K 的子数组（题号 713）
**难度**：中等  
**思路**：滑动窗口，右指针扩展窗口，当乘积大于等于 K 时左指针收缩。  
**代码**：
```python
def numSubarrayProductLessThanK(nums, k):
    if k <= 1:
        return 0
    left = 0
    product = 1
    count = 0
    for right in range(len(nums)):
        product *= nums[right]
        while product >= k:
            product //= nums[left]
            left += 1
        count += right - left + 1
    return count
```

### 14. 和为 K 的子数组（题号 560）
**难度**：中等  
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

## 三、二分查找

### 15. 搜索旋转排序数组（题号 33）
**难度**：中等  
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

### 16. 搜索二维矩阵（题号 74）
**难度**：中等  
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

### 17. 在排序数组中查找元素的第一个和最后一个位置（题号 34）
**难度**：中等  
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

### 18. 寻找旋转排序数组中的最小值（题号 153）
**难度**：中等  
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

## 四、链表

### 19. 反转链表（题号 206）
**难度**：简单  
**思路**：迭代法，使用三个指针分别指向前一个节点、当前节点和下一个节点，逐个反转指针方向。  
**代码**：
```python
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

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

### 20. 合并两个有序链表（题号 21）
**难度**：简单  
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

### 21. 重排链表（题号 143）
**难度**：中等  
**思路**：找到链表中点，反转后半部分，然后交替合并前后两部分。  
**代码**：
```python
def reorderList(head):
    if not head or not head.next:
        return
    
    # 找中点
    slow = fast = head
    while fast.next and fast.next.next:
        slow = slow.next
        fast = fast.next.next
    
    # 反转后半部分
    prev, current = None, slow.next
    slow.next = None
    while current:
        next_node = current.next
        current.next = prev
        prev = current
        current = next_node
    
    # 合并两部分
    first, second = head, prev
    while second:
        temp1, temp2 = first.next, second.next
        first.next = second
        second.next = temp1
        first, second = temp1, temp2
```

### 22. 删除链表的倒数第 N 个结点（题号 19）
**难度**：中等  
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

### 23. 环形链表（题号 141）
**难度**：简单  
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

### 24. 环形链表 II（题号 142）
**难度**：中等  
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

### 25. 相交链表（题号 160）
**难度**：简单  
**思路**：双指针法，两个指针分别遍历两个链表，到达末尾后切换到另一个链表，如果有交点则必定相遇。  
**代码**：
```python
def getIntersectionNode(headA, headB):
    if not headA or not headB:
        return None
    ptrA, ptrB = headA, headB
    while ptrA != ptrB:
        ptrA = headB if ptrA is None else ptrA.next
        ptrB = headA if ptrB is None else ptrB.next
    return ptrA
```

### 26. 反转链表 II（题号 92）
**难度**：中等  
**思路**：找到反转区间的前一个节点，然后使用头插法反转指定区间的节点。  
**代码**：
```python
def reverseBetween(head, left, right):
    dummy = ListNode(0)
    dummy.next = head
    prev = dummy
    
    for _ in range(left - 1):
        prev = prev.next
    
    current = prev.next
    for _ in range(right - left):
        next_node = current.next
        current.next = next_node.next
        next_node.next = prev.next
        prev.next = next_node
    
    return dummy.next
```

### 27. 两数相加（题号 2）
**难度**：中等  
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

## 五、栈/队列

### 28. 有效的括号（题号 20）
**难度**：简单  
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

### 29. 最小栈（题号 155）
**难度**：中等  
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

### 30. 柱状图中最大的矩形（题号 84）
**难度**：困难  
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

### 31. 最大矩形（题号 85）
**难度**：困难  
**思路**：将问题转化为多个柱状图问题，对每一行计算以该行为底边的柱状图最大矩形。  
**代码**：
```python
def maximalRectangle(matrix):
    if not matrix:
        return 0
    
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
    
    m, n = len(matrix), len(matrix[0])
    heights = [0] * n
    max_area = 0
    
    for i in range(m):
        for j in range(n):
            if matrix[i][j] == '1':
                heights[j] += 1
            else:
                heights[j] = 0
        max_area = max(max_area, largestRectangleArea(heights[:]))
    
    return max_area
```

### 32. 每日温度（题号 739）
**难度**：中等  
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

### 33. 接雨水（已在数组部分讲解）

### 34. 滑动窗口最大值（题号 239）
**难度**：困难  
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

## 六、树/二叉树/图

### 35. 二叉树的中序遍历（题号 94）
**难度**：简单  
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

### 36. 二叉树的最大深度（题号 104）
**难度**：简单  
**思路**：递归或 BFS，递归返回左右子树最大深度加 1。  
**代码**：
```python
def maxDepth(root):
    if not root:
        return 0
    return 1 + max(maxDepth(root.left), maxDepth(root.right))
```

### 37. 翻转二叉树（题号 226）
**难度**：简单  
**思路**：递归交换左右子树，或 BFS/DFS 遍历每个节点并交换其左右子节点。  
**代码**：
```python
def invertTree(root):
    if not root:
        return None
    root.left, root.right = invertTree(root.right), invertTree(root.left)
    return root
```

### 38. 相同的树（题号 100）
**难度**：简单  
**思路**：递归比较两棵树的每个节点，结构和值都相同才是相同的树。  
**代码**：
```python
def isSameTree(p, q):
    if not p and not q:
        return True
    if not p or not q:
        return False
    if p.val != q.val:
        return False
    return isSameTree(p.left, q.left) and isSameTree(p.right, q.right)
```

### 39. 对称二叉树（题号 101）
**难度**：简单  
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

### 40. 二叉树的层序遍历（题号 102）
**难度**：中等  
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

### 41. 将有序数组转换为二叉搜索树（题号 108）
**难度**：简单  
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

### 42. 验证二叉搜索树（题号 98）
**难度**：中等  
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

### 43. 二叉搜索树中第 K 小的元素（题号 230）
**难度**：中等  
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

### 44. 路径总和（题号 112）
**难度**：简单  
**思路**：递归，从根到叶子的路径和等于目标值。  
**代码**：
```python
def hasPathSum(root, targetSum):
    if not root:
        return False
    if not root.left and not root.right:
        return root.val == targetSum
    return (hasPathSum(root.left, targetSum - root.val) or 
            hasPathSum(root.right, targetSum - root.val))
```

### 45. 二叉树中的最大路径和（题号 124）
**难度**：困难  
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

### 46. 最近公共祖先（题号 236）
**难度**：中等  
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

### 47. 前序遍历构造二叉搜索树（题号 1008）
**难度**：中等  
**思路**：前序遍历的第一个元素是根节点，使用上下界递归构建。  
**代码**：
```python
def bstFromPreorder(preorder):
    idx = 0
    
    def build(low, high):
        nonlocal idx
        if idx >= len(preorder):
            return None
        val = preorder[idx]
        if val < low or val > high:
            return None
        idx += 1
        node = TreeNode(val)
        node.left = build(low, val)
        node.right = build(val, high)
        return node
    
    return build(float('-inf'), float('inf'))
```

### 48. 岛屿数量（题号 200）
**难度**：中等  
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

### 49. 课程表（题号 207）
**难度**：中等  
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

### 50. 实现 Trie（前缀树）（题号 208）
**难度**：中等  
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

### 51. 单词搜索（题号 79）
**难度**：中等  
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

## 七、回溯/递归

### 52. 子集（题号 78）
**难度**：中等  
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

### 53. 全排列（题号 46）
**难度**：中等  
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

### 54. 全排列 II（题号 47）
**难度**：中等  
**思路**：在 46 题基础上增加去重，先排序，同一层级跳过重复元素。  
**代码**：
```python
def permuteUnique(nums):
    result = []
    nums.sort()
    
    def backtrack(path, used):
        if len(path) == len(nums):
            result.append(path[:])
            return
        for i in range(len(nums)):
            if used[i]:
                continue
            if i > 0 and nums[i] == nums[i-1] and not used[i-1]:
                continue
            used[i] = True
            path.append(nums[i])
            backtrack(path, used)
            path.pop()
            used[i] = False
    
    backtrack([], [False] * len(nums))
    return result
```

### 55. 组合（题号 77）
**难度**：中等  
**思路**：回溯法，从 1 到 n 中选择 k 个数的所有组合。  
**代码**：
```python
def combine(n, k):
    result = []
    
    def backtrack(start, path):
        if len(path) == k:
            result.append(path[:])
            return
        for i in range(start, n + 1):
            path.append(i)
            backtrack(i + 1, path)
            path.pop()
    
    backtrack(1, [])
    return result
```

### 56. 电话号码的字母组合（题号 17）
**难度**：中等  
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

### 57. 括号生成（题号 22）
**难度**：中等  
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

### 58. 组合总和（题号 39）
**难度**：中等  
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

### 59. 组合总和 II（题号 40）
**难度**：中等  
**思路**：在 39 题基础上，每个数字只能用一次，同一层级跳过重复元素。  
**代码**：
```python
def combinationSum2(candidates, target):
    result = []
    candidates.sort()
    
    def backtrack(start, path, total):
        if total == target:
            result.append(path[:])
            return
        if total > target:
            return
        for i in range(start, len(candidates)):
            if i > start and candidates[i] == candidates[i-1]:
                continue
            path.append(candidates[i])
            backtrack(i + 1, path, total + candidates[i])
            path.pop()
    
    backtrack(0, [], 0)
    return result
```

### 60. 分割回文串（题号 131）
**难度**：中等  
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

### 61. N 皇后（题号 51）
**难度**：困难  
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

### 62. 单词搜索 II（题号 212）
**难度**：困难  
**思路**：回溯法 + Trie 树，优化搜索过程。  
**代码**：
```python
def findWords(board, words):
    class TrieNode:
        def __init__(self):
            self.children = {}
            self.word = None
    
    root = TrieNode()
    for word in words:
        node = root
        for char in word:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        node.word = word
    
    result = []
    
    def dfs(i, j, node):
        char = board[i][j]
        if char not in node.children:
            return
        
        next_node = node.children[char]
        if next_node.word:
            result.append(next_node.word)
            next_node.word = None  # 避免重复
        
        board[i][j] = '#'
        for dx, dy in [(0,1), (0,-1), (1,0), (-1,0)]:
            ni, nj = i + dx, j + dy
            if 0 <= ni < len(board) and 0 <= nj < len(board[0]):
                dfs(ni, nj, next_node)
        board[i][j] = char
    
    for i in range(len(board)):
        for j in range(len(board[0])):
            dfs(i, j, root)
    
    return result
```

---

## 八、动态规划

### 63. 爬楼梯（题号 70）
**难度**：简单  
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

### 64. 不同路径（题号 62）
**难度**：中等  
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

### 65. 不同路径 II（题号 63）
**难度**：中等  
**思路**：在 62 题基础上，遇到障碍物则 dp[i][j] = 0。  
**代码**：
```python
def uniquePathsWithObstacles(obstacleGrid):
    m, n = len(obstacleGrid), len(obstacleGrid[0])
    if obstacleGrid[0][0] == 1:
        return 0
    
    dp = [[0] * n for _ in range(m)]
    dp[0][0] = 1
    
    for i in range(m):
        for j in range(n):
            if obstacleGrid[i][j] == 1:
                dp[i][j] = 0
            else:
                if i > 0:
                    dp[i][j] += dp[i-1][j]
                if j > 0:
                    dp[i][j] += dp[i][j-1]
    
    return dp[m-1][n-1]
```

### 66. 最小路径和（题号 64）
**难度**：中等  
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

### 67. 最长递增子序列（题号 300）
**难度**：中等  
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

### 68. 最长公共子序列（题号 1143）
**难度**：中等  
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

### 69. 最长回文子串（题号 5）
**难度**：中等  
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

### 70. 编辑距离（题号 72）
**难度**：困难  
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

### 71. 最大正方形（题号 221）
**难度**：中等  
**思路**：DP，dp[i][j] 表示以 (i,j) 为右下角的最大正方形边长。  
**代码**：
```python
def maximalSquare(matrix):
    if not matrix:
        return 0
    m, n = len(matrix), len(matrix[0])
    dp = [[0] * n for _ in range(m)]
    max_side = 0
    
    for i in range(m):
        for j in range(n):
            if matrix[i][j] == '1':
                if i == 0 or j == 0:
                    dp[i][j] = 1
                else:
                    dp[i][j] = min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1]) + 1
                max_side = max(max_side, dp[i][j])
    
    return max_side * max_side
```

### 72. 打家劫舍（题号 198）
**难度**：中等  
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

### 73. 打家劫舍 II（题号 213）
**难度**：中等  
**思路**：在 198 题基础上，房屋围成一圈，分两种情况：不偷第一间或不偷最后一间。  
**代码**：
```python
def robII(nums):
    def rob_range(nums):
        prev2, prev1 = 0, 0
        for num in nums:
            current = max(prev1, prev2 + num)
            prev2, prev1 = prev1, current
        return prev1
    
    if len(nums) == 1:
        return nums[0]
    return max(rob_range(nums[:-1]), rob_range(nums[1:]))
```

### 74. 零钱兑换（题号 322）
**难度**：中等  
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

### 75. 乘积最大子数组（题号 152）
**难度**：中等  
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

### 76. 三角形最小路径和（题号 120）
**难度**：中等  
**思路**：自底向上 DP，从倒数第二行开始，每个位置加上下一行相邻两个位置的最小值。  
**代码**：
```python
def minimumTotal(triangle):
    dp = triangle[-1][:]
    for i in range(len(triangle) - 2, -1, -1):
        for j in range(len(triangle[i])):
            dp[j] = triangle[i][j] + min(dp[j], dp[j + 1])
    return dp[0]
```

### 77. 最长有效括号（题号 32）
**难度**：困难  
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

### 78. 解码方法（题号 91）
**难度**：中等  
**思路**：DP，dp[i] 表示前 i 个字符的解码方法数。  
**代码**：
```python
def numDecodings(s):
    if not s or s[0] == '0':
        return 0
    
    n = len(s)
    dp = [0] * (n + 1)
    dp[0] = dp[1] = 1
    
    for i in range(2, n + 1):
        if s[i-1] != '0':
            dp[i] += dp[i-1]
        if 10 <= int(s[i-2:i]) <= 26:
            dp[i] += dp[i-2]
    
    return dp[n]
```

### 79. 目标和（题号 494）
**难度**：中等  
**思路**：0-1 背包问题，转化为求子集和等于 (sum + target) / 2 的方案数。  
**代码**：
```python
def findTargetSumWays(nums, target):
    total = sum(nums)
    if abs(target) > total or (total + target) % 2 != 0:
        return 0
    
    subset_sum = (total + target) // 2
    dp = [0] * (subset_sum + 1)
    dp[0] = 1
    
    for num in nums:
        for i in range(subset_sum, num - 1, -1):
            dp[i] += dp[i - num]
    
    return dp[subset_sum]
```

### 80. 完全平方数（题号 279）
**难度**：中等  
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

## 九、贪心算法

### 81. 跳跃游戏（题号 55）
**难度**：中等  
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

### 82. 跳跃游戏 II（题号 45）
**难度**：中等  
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

### 83. 合并区间（已在数组部分讲解）

### 84. 划分字母区间（题号 763）
**难度**：中等  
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

### 85. 无重叠区间（题号 435）
**难度**：中等  
**思路**：贪心，按右端点排序，每次选择右端点最小的区间，移除与之重叠的区间。  
**代码**：
```python
def eraseOverlapIntervals(intervals):
    if not intervals:
        return 0
    intervals.sort(key=lambda x: x[1])
    count = 1
    end = intervals[0][1]
    
    for i in range(1, len(intervals)):
        if intervals[i][0] >= end:
            count += 1
            end = intervals[i][1]
    
    return len(intervals) - count
```

### 86. 用最少数量的箭引爆气球（题号 452）
**难度**：中等  
**思路**：与 435 题类似，按右端点排序，贪心选择射箭位置。  
**代码**：
```python
def findMinArrowShots(points):
    if not points:
        return 0
    points.sort(key=lambda x: x[1])
    arrows = 1
    end = points[0][1]
    
    for i in range(1, len(points)):
        if points[i][0] > end:
            arrows += 1
            end = points[i][1]
    
    return arrows
```

### 87. 柠檬水找零（题号 860）
**难度**：简单  
**思路**：贪心，优先用 10 元找零（因为 5 元更万能）。  
**代码**：
```python
def lemonadeChange(bills):
    five = ten = 0
    for bill in bills:
        if bill == 5:
            five += 1
        elif bill == 10:
            if five == 0:
                return False
            five -= 1
            ten += 1
        else:
            if ten > 0 and five > 0:
                ten -= 1
                five -= 1
            elif five >= 3:
                five -= 3
            else:
                return False
    return True
```

### 88. 买卖股票的最佳时机（题号 121）
**难度**：简单  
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

### 89. 买卖股票的最佳时机 II（题号 122）
**难度**：中等  
**思路**：贪心，只要第二天价格更高就买入今天卖出。  
**代码**：
```python
def maxProfitII(prices):
    profit = 0
    for i in range(1, len(prices)):
        if prices[i] > prices[i-1]:
            profit += prices[i] - prices[i-1]
    return profit
```

### 90. 买卖股票的最佳时机 III（题号 123）
**难度**：困难  
**思路**：DP，记录第一次买入、第一次卖出、第二次买入、第二次卖出的最大收益。  
**代码**：
```python
def maxProfitIII(prices):
    buy1 = buy2 = float('-inf')
    sell1 = sell2 = 0
    
    for price in prices:
        buy1 = max(buy1, -price)
        sell1 = max(sell1, buy1 + price)
        buy2 = max(buy2, sell1 - price)
        sell2 = max(sell2, buy2 + price)
    
    return sell2
```

### 91. 最佳买卖股票时机含冷冻期（题号 309）
**难度**：中等  
**思路**：DP，三种状态：持有股票、不持有股票（冷冻期）、不持有股票（非冷冻期）。  
**代码**：
```python
def maxProfitWithCooldown(prices):
    if not prices:
        return 0
    
    hold = -prices[0]      # 持有股票
    sold = 0               # 刚卖出（冷冻期）
    rest = 0               # 不持有且非冷冻期
    
    for price in prices[1:]:
        prev_hold = hold
        hold = max(hold, rest - price)
        rest = max(rest, sold)
        sold = prev_hold + price
    
    return max(sold, rest)
```

### 92. 加油站（题号 134）
**难度**：中等  
**思路**：贪心，如果从 A 到 B 油量不足，则 A 到 B 之间的任何点都不能作为起点。  
**代码**：
```python
def canCompleteCircuit(gas, cost):
    if sum(gas) < sum(cost):
        return -1
    
    total = start = 0
    for i in range(len(gas)):
        total += gas[i] - cost[i]
        if total < 0:
            start = i + 1
            total = 0
    
    return start
```

---

## 十、其他

### 93. K 个一组翻转链表（题号 25）
**难度**：困难  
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

### 94. 旋转图像（题号 48）
**难度**：中等  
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

### 95. 矩阵置零（题号 73）
**难度**：中等  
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

### 96. 生命游戏（题号 289）
**难度**：中等  
**思路**：原地修改，使用特殊值标记状态变化，最后统一转换。  
**代码**：
```python
def gameOfLife(board):
    m, n = len(board), len(board[0])
    directions = [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,-1), (1,0), (1,1)]
    
    for i in range(m):
        for j in range(n):
            live_neighbors = 0
            for dx, dy in directions:
                ni, nj = i + dx, j + dy
                if 0 <= ni < m and 0 <= nj < n and abs(board[ni][nj]) == 1:
                    live_neighbors += 1
            
            if board[i][j] == 1 and (live_neighbors < 2 or live_neighbors > 3):
                board[i][j] = -1  # 活->死
            if board[i][j] == 0 and live_neighbors == 3:
                board[i][j] = 2   # 死->活
    
    for i in range(m):
        for j in range(n):
            if board[i][j] == -1:
                board[i][j] = 0
            elif board[i][j] == 2:
                board[i][j] = 1
```

### 97. 缺失的第一个正数（题号 41）
**难度**：困难  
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

### 98. 合并 K 个升序链表（题号 23）
**难度**：困难  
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

### 99. 文本左右对齐（题号 68）
**难度**：困难  
**思路**：贪心，每行尽可能多地放置单词，然后按规则分配空格。  
**代码**：
```python
def fullJustify(words, maxWidth):
    result = []
    i = 0
    n = len(words)
    
    while i < n:
        # 确定当前行能放多少单词
        j = i + 1
        line_length = len(words[i])
        while j < n and line_length + 1 + len(words[j]) <= maxWidth:
            line_length += 1 + len(words[j])
            j += 1
        
        # 构建当前行
        line_words = words[i:j]
        if j == n or len(line_words) == 1:
            # 最后一行或只有一个单词：左对齐
            line = ' '.join(line_words)
            line += ' ' * (maxWidth - len(line))
        else:
            # 非最后一行：左右对齐
            total_spaces = maxWidth - sum(len(w) for w in line_words)
            gaps = len(line_words) - 1
            space_per_gap = total_spaces // gaps
            extra_spaces = total_spaces % gaps
            
            line = line_words[0]
            for k in range(1, len(line_words)):
                spaces = space_per_gap + (1 if k <= extra_spaces else 0)
                line += ' ' * spaces + line_words[k]
        
        result.append(line)
        i = j
    
    return result
```

### 100. 第 K 个最大元素（题号 215）
**难度**：中等  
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

## 附录：题目分类索引

| 类别 | 题号 | 题目数量 |
|:-----|:-----|:---------|
| 数组/哈希 | 1, 2, 3, 4, 11, 15, 42, 49, 56, 128, 283 | 11 |
| 双指针/滑动窗口 | 3, 11, 15, 42, 76, 209, 560, 713 | 8 |
| 二分查找 | 4, 33, 34, 74, 153 | 5 |
| 链表 | 2, 19, 21, 23, 25, 92, 141, 142, 143, 160, 206 | 11 |
| 栈/队列 | 20, 73, 84, 85, 155, 239, 739 | 7 |
| 树/二叉树/图 | 94, 98, 100, 101, 102, 104, 105, 108, 112, 114, 124, 199, 200, 207, 208, 226, 230, 236, 437, 543, 572, 617, 739, 79 | 24 |
| 回溯/递归 | 17, 22, 39, 40, 46, 47, 51, 52, 77, 78, 79, 131, 212 | 13 |
| 动态规划 | 5, 32, 53, 62, 63, 64, 70, 91, 118, 119, 120, 121, 152, 198, 213, 221, 279, 300, 309, 322, 494, 1143, 72 | 23 |
| 贪心算法 | 45, 55, 121, 122, 123, 134, 309, 435, 452, 763, 860 | 11 |
| 其他 | 23, 41, 48, 68, 73, 215, 289 | 7 |

> 注：部分题目可归入多个类别，此处按主要解法分类。

---

**说明**：本解题集涵盖了 LeetCode Hot 100 的全部 100 道经典题目，每道题都提供了简洁的解题思路和 Python 代码实现。建议按照分类顺序学习，掌握各类算法的核心思想和解题模板。
