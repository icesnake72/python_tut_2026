# 배열(리스트)의 평균값을 구하여 반환하세요
# [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
# [89, 90, 91, 92, 93, 94, 95, 96, 97, 98, 99]
def solution1(numbers):
  t = 0
  for n in numbers:
    t += n
    
  answer = t / len(numbers)    
  return answer

# [1, 2, 3, 4, 5] ==> [5, 4, 3, 2, 1]
# [1, 0, 1, 1, 1, 3, 5] ==>	[5, 3, 1, 1, 1, 0, 1]
def solution2(num_list):
  c = len(num_list) # 개수를 구함
  # num_list[0] # 리스트의 첫번째 아이템
  # num_list[c-1] # 리스트의 마지막 아이템
  new_li = [] # 빈 리스트
  
  # for문을 이용하여 인덱스를 생성한다.
  for i in range(c-1, -1, -1):  # c-1: 마지막 인덱스, -1:0까지 간다는 끝값을 의미, -1:스텝, -1씩 증가(1씩 감소)
    new_li.append(num_list[i])  
    # print(num_list[i], end=' ')
  return new_li


def solution3(num_list):
  return num_list[::-1]


print(solution1([1, 2, 3, 4, 5, 6, 7, 8, 9, 10]))
print(solution1([89, 90, 91, 92, 93, 94, 95, 96, 97, 98, 99]))

print(solution2([1, 2, 3, 4, 5]))
print(solution2([1, 0, 1, 1, 1, 3, 5]))

print(solution3([1, 2, 3, 4, 5]))
print(solution3([1, 0, 1, 1, 1, 3, 5]))