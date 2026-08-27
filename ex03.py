# // : 몫
# % : 나머지
# / : 나누기 ---> 결과가 실수형

# 삼항 연산자: 값1 if 조건식 else 값2, 조건식이 참이면 값1이, 거짓이면 값2가 선택된다.

# 함수(function): 특정 기능을 구현하기 위한 코드 블럭(단위), 절대로 스스로 실행되지 않는다.
# 호출되어야 실행된다.
# 함수는 정의(define)와 호출(Call)의 개념이 반드시 있다.
# 함수는 정의가 있어야 호출을 할 수 있다.
# 함수내부에서 return 이라는 키워드를 만나면 그 즉시 반환값이 호출부에 반환되고 함수는 종료된다!

'''
def 함수의이름(매개변수1, 매개변수2, ..., 매개변수n):
'''
# 두 수의 크기를 비교하는 함수를 구현하세요
def compare_nums(num1, num2):
  # num1과 num2가 같으면 1, 다르면 -1을 반환  
  answer = 1 if num1 == num2 else -1  
  return answer


def age_func(age):
  answer = 2022 - age + 1
  return answer

def solution1(angle):  
  if 0 < angle and angle < 90:  # 0 < angle < 90
    return 1
  
  if angle == 90:
    return 2
  
  if 90 < angle < 180:
    return 3
  
  if angle == 180:
    return 4
    
  return None

'''
n	  k	result
10	3	124,000
64	6	768,000
'''
def solution2(n, k):
  answer = n * 12000  # 양꼬치 인분수 * 12000원하여 금액을 구함
  s = n // 10 # 서비스 음료의 개수를 구한다.
  r = (k - s) * 2000  # 서비스 음료의 개수를 제외한 실제 음료수 값을 구한다
  answer += r # 최종 계산 금액을 구한다
  
  return answer


# n이하의 짝수를 모두 더한 값을 반환
# 0 + 2 + 4 + 6 + 8 + 10
def solution3(n):
  t = 0   # 누적 변수를 선언하고 0으로 초기화해둔다
  for c in range(2, n+1, 2): # [0, 1, 2, 3, 4, ... 9], range에 값을 두개 주면(start, end)이다. [2,3,4,5,6 ... n-1], (start, end, step)
    # print(c, end=' ')
    t += c
  return t


result = compare_nums(1,2)
print(f'결과: {result}')
print(f'결과: {compare_nums(2,2)}')

print(age_func(40))
print(age_func(23))

print(solution1(70))
print(solution1(91))
print(solution1(180))

print(solution2(10, 3))
print(solution2(64, 6))

print(solution3(10))
print(solution3(4))