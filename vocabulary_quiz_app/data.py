from __future__ import annotations

from vocabulary_quiz_app.quiz_logic import Word

# 카테고리 이름별로 사용할 단어장을 나누어 저장한다.
# basic은 기존 기본 단어장이고, 나머지는 새로 추가된 주제별 단어장이다.
WORDS: dict[str, list[Word]] = {
    "basic": [
        Word(term="apple", meaning="사과"),
        Word(term="book", meaning="책"),
        Word(term="chair", meaning="의자"),
        Word(term="door", meaning="문"),
        Word(term="flower", meaning="꽃"),
        Word(term="friend", meaning="친구"),
        Word(term="music", meaning="음악"),
        Word(term="school", meaning="학교"),
        Word(term="summer", meaning="여름"),
        Word(term="water", meaning="물"),
    ],
    "animal": [
        Word(term="dog", meaning="개"),
        Word(term="cat", meaning="고양이"),
        Word(term="bird", meaning="새"),
        Word(term="fish", meaning="물고기"),
        Word(term="horse", meaning="말"),
        Word(term="cow", meaning="소"),
        Word(term="pig", meaning="돼지"),
        Word(term="lion", meaning="사자"),
        Word(term="tiger", meaning="호랑이"),
        Word(term="bear", meaning="곰"),
    ],
    "space": [
        Word(term="sun", meaning="태양"),
        Word(term="moon", meaning="달"),
        Word(term="mercury", meaning="수성"),
        Word(term="venus", meaning="금성"),
        Word(term="earth", meaning="지구"),
        Word(term="mars", meaning="화성"),
        Word(term="jupiter", meaning="목성"),
        Word(term="saturn", meaning="토성"),
        Word(term="uranus", meaning="천왕성"),
        Word(term="neptune", meaning="해왕성"),
    ],
    "flower": [
        Word(term="rose", meaning="장미"),
        Word(term="tulip", meaning="튤립"),
        Word(term="lily", meaning="백합"),
        Word(term="sunflower", meaning="해바라기"),
        Word(term="daisy", meaning="데이지"),
        Word(term="lotus", meaning="연꽃"),
        Word(term="violet", meaning="제비꽃"),
        Word(term="orchid", meaning="난초"),
        Word(term="cherry blossom", meaning="벚꽃"),
        Word(term="cosmos", meaning="코스모스"),
    ],
    "country": [
        Word(term="Korea", meaning="한국"),
        Word(term="Japan", meaning="일본"),
        Word(term="China", meaning="중국"),
        Word(term="France", meaning="프랑스"),
        Word(term="Germany", meaning="독일"),
        Word(term="Italy", meaning="이탈리아"),
        Word(term="Canada", meaning="캐나다"),
        Word(term="Brazil", meaning="브라질"),
        Word(term="India", meaning="인도"),
        Word(term="Egypt", meaning="이집트"),
    ],
}
