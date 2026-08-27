'''
requests:
URL을 주어 해당 서버로부터 데이터를 요청하는 파이썬의 외부 모듈
'''

# requests라는 모듈을 불러온다.
import requests, sys

url = 'https://newsapi.org/v2/top-headlines?country=us&category=business&apiKey=739904b4b49c4cd1b425a7dc29361092'

# 위 url의 서버에 요청을 보내고 응답을 받아서 res라는 객체에 저장한다.
res = requests.get(url)
if res.status_code != 200:  # 응답 코드가 200이 아니면 실패!!!
  print('요청실패!!!')
  sys.exit(-1)  # 프로그램 즉시 종료!!
  
# print(res.json())
data = res.json()
# print(type(data)) # 변수의 데이터 타입을 파악하는게 매우 중요!!!

# dictionary data의 키(key)들을 알아보기
print(data.keys())

print(f"status : {data['status']}")
print(f"totalResults : {data['totalResults']}")
# print(f"articles : {data['articles']}")

# articles(list)항목의 모든 데이터들을 순회하면서...
for article in data['articles']:  # 여기서 article은 dict 이다
  print( f"제목: {article['title']}" )  # article의 'title'이라는 항목의 value를 가져온다
  print( f"저자: {article['author']}" )
  print( f"url: {article['url']}" )
  print( f"발행처: {article['source']['name']}" )
  print()

