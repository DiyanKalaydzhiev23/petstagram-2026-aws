class Solution:
    def minSubArrayLen(self, target: int, nums: list[int]) -> int:
        left, right = 0, 0
        current_sum = 0
        min_length = float('inf')

        while right <= len(nums):
            if current_sum < target:
                if right >= len(nums):
                    break
                current_sum += nums[right]
                right += 1
            else:
                min_length = min(min_length, right - left)
                current_sum -= nums[left]
                left += 1

        return 0 if min_length == float('inf') else min_length


s = Solution()
print(s.minSubArrayLen(7, [2,3,1,2,4,3]))