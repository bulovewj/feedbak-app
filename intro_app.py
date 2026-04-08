import streamlit as st
import anthropic

st.set_page_config(
    page_title="나를 소개해요!",
    page_icon="👋",
    layout="centered"
)

client = anthropic.Anthropic()

st.markdown("""
<style>
    .stButton > button {
        width: 100%;
        font-size: 18px;
        border-radius: 12px;
        padding: 12px;
        margin: 4px 0;
    }
    .big-title {
        font-size: 36px;
        text-align: center;
        font-weight: bold;
        padding: 20px 0;
    }
    .card {
        background-color: #f0f8ff;
        padding: 24px;
        border-radius: 15px;
        border: 2px solid #4CAF50;
        font-size: 18px;
        line-height: 2.0;
        white-space: pre-wrap;
    }
    .section-title {
        font-size: 20px;
        font-weight: bold;
        margin-top: 20px;
        margin-bottom: 8px;
    }
</style>
""", unsafe_allow_html=True)

if "mode" not in st.session_state:
    st.session_state.mode = None
if "result" not in st.session_state:
    st.session_state.result = None
if "result_label" not in st.session_state:
    st.session_state.result_label = ""

DIRECT = "✏️ 직접 입력"


def resolve(selected, custom):
    c = custom.strip() if custom else ""
    return c if (selected == DIRECT and c) else selected


def resolve_multi(selected_list, custom):
    c = custom.strip() if custom else ""
    result = [x for x in selected_list if x != DIRECT]
    if DIRECT in selected_list and c:
        result.append(c)
    return result


def generate_self_intro(data):
    hobbies_str = ", ".join(data["hobbies"]) if data["hobbies"] else "없음"
    skills_str = ", ".join(data["skills"]) if data["skills"] else "없음"
    ai_exp_str = ", ".join(data["ai_experience"]) if data["ai_experience"] else "없음"
    extra = f'\n- 내가 하고 싶은 말: {data["extra_message"]}' if data["extra_message"] else ""

    prompt = f"""초등학생이 새 학기 첫날 자기소개를 하려고 해요.
아래 정보를 바탕으로 자연스럽고 재미있는 자기소개 글을 써주세요.

- 이름: {data["name"]}
- 학년/반: {data["grade"]}학년 {data["class_num"]}반
- 외모: {data["hair_style"]} 머리, 머리색 {data["hair_color"]}, 안경 {data["glasses"]}
- 성격: {data["personality"]}
- 취미: {hobbies_str}
- 잘하는 것: {skills_str}
- AI를 얼마나 알아요: {data["ai_level"]}
- AI로 해본 것: {ai_exp_str}
- AI에 대한 생각: {data["ai_feeling"]}{extra}

조건:
- 초등학생이 직접 말하는 것처럼 친근하고 밝은 말투로 써주세요
- 5~8문장 정도로 짧고 간결하게
- '내가 하고 싶은 말'이 있으면 자연스럽게 녹여주세요
- 이모지를 2~3개 자연스럽게 포함
- 반드시 "앞으로 잘 부탁드려요!"로 마무리"""

    message = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=600,
        messages=[{"role": "user", "content": prompt}]
    )
    return message.content[0].text


def generate_class_intro(data):
    rules_str = ", ".join(data["rules"]) if data["rules"] else "아직 없음"
    fun_str = ", ".join(data["fun_facts"]) if data["fun_facts"] else "아직 모름"
    extra = f'\n- 하고 싶은 말: {data["extra_message"]}' if data["extra_message"] else ""

    prompt = f"""초등학생이 새 학기 첫날 우리 반 소개를 하려고 해요.
아래 정보를 바탕으로 자연스럽고 재미있는 반 소개 글을 써주세요.

- 학년/반: {data["grade"]}학년 {data["class_num"]}반
- 담임 선생님: {data["teacher"]} 선생님
- 반 친구들 분위기: {data["atmosphere"]}
- 우리 반 규칙: {rules_str}
- 우리 반 재미있는 점: {fun_str}
- 반 목표: {data["goal"]}{extra}

조건:
- 초등학생이 직접 말하는 것처럼 친근하고 밝은 말투로 써주세요
- 5~8문장 정도로 짧고 간결하게
- '하고 싶은 말'이 있으면 자연스럽게 녹여주세요
- 이모지를 2~3개 자연스럽게 포함
- 반드시 "앞으로 잘 부탁드려요!"로 마무리"""

    message = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=600,
        messages=[{"role": "user", "content": prompt}]
    )
    return message.content[0].text


# ──────────────────────────────
# 시작 화면
# ──────────────────────────────
if st.session_state.mode is None:
    st.markdown("<div class='big-title'>안녕하세요! 👋</div>", unsafe_allow_html=True)
    st.markdown("#### AI 동아리에 온 것을 환영합니다. 자신을 소개해봐요!")
    st.markdown("---")
    st.markdown("### 무엇을 소개할까요?")
    st.write("")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("👤 나를 소개할게요", use_container_width=True):
            st.session_state.mode = "self"
            st.session_state.result = None
            st.rerun()
    with col2:
        if st.button("🏫 우리 반을 소개할게요", use_container_width=True):
            st.session_state.mode = "class"
            st.session_state.result = None
            st.rerun()

# ──────────────────────────────
# 나를 소개할게요
# ──────────────────────────────
elif st.session_state.mode == "self":
    st.markdown("### 👤 나를 소개할게요")
    if st.button("← 처음으로"):
        st.session_state.mode = None
        st.session_state.result = None
        st.rerun()

    # 기본 정보
    st.markdown("<div class='section-title'>📋 기본 정보</div>", unsafe_allow_html=True)
    name = st.text_input("이름이 뭐예요?", placeholder="예: 김지우")
    col1, col2 = st.columns(2)
    with col1:
        grade = st.radio("학년", [1, 2, 3, 4, 5, 6], horizontal=True)
    with col2:
        class_num = st.radio("반", [1, 2, 3, 4, 5, 6], horizontal=True)

    # 외모
    st.markdown("<div class='section-title'>👀 외모</div>", unsafe_allow_html=True)

    hair_style = st.radio("머리 스타일", ["단발", "긴머리", "짧은머리", "곱슬머리", DIRECT], horizontal=True)
    hair_style_custom = st.text_input("머리 스타일을 입력해요", placeholder="예: 반묶음, 포니테일 ...") if hair_style == DIRECT else ""

    hair_color = st.radio("머리 색", ["검정", "갈색", "금색", DIRECT], horizontal=True)
    hair_color_custom = st.text_input("머리 색을 입력해요", placeholder="예: 밝은 갈색 ...") if hair_color == DIRECT else ""

    glasses = st.radio("안경", ["있어요", "없어요", DIRECT], horizontal=True)
    glasses_custom = st.text_input("안경 관련해서 직접 입력해요", placeholder="예: 선글라스를 써요 ...") if glasses == DIRECT else ""

    # 성격
    st.markdown("<div class='section-title'>😊 성격</div>", unsafe_allow_html=True)
    personality = st.radio("내 성격은?", ["활발함", "조용함", "웃김", "용감함", "친절함", DIRECT], horizontal=True)
    personality_custom = st.text_input("성격을 직접 입력해요", placeholder="예: 수줍음이 많아요 ...") if personality == DIRECT else ""

    # 취미
    st.markdown("<div class='section-title'>🎮 취미 (여러 개 선택 가능)</div>", unsafe_allow_html=True)
    hobbies = st.multiselect("좋아하는 것", ["축구", "농구", "그림", "게임", "독서", "노래", "춤", "요리", "수영", "자전거", DIRECT])
    hobbies_custom = st.text_input("취미를 직접 입력해요", placeholder="예: 레고 만들기, 낚시 ...") if DIRECT in hobbies else ""

    # 잘하는 것
    st.markdown("<div class='section-title'>⭐ 잘하는 것 (여러 개 선택 가능)</div>", unsafe_allow_html=True)
    skills = st.multiselect("특기는?", ["달리기", "수학", "그림그리기", "노래", "춤", "요리", "글쓰기", "태권도", "수영", "악기", DIRECT])
    skills_custom = st.text_input("특기를 직접 입력해요", placeholder="예: 종이접기, 줄넘기 ...") if DIRECT in skills else ""

    # AI
    st.markdown("<div class='section-title'>🤖 AI에 대해</div>", unsafe_allow_html=True)
    ai_level = st.radio("AI에 대해 얼마나 알아요?", ["오늘 처음 들어봐요", "이름만 알아요", "조금 써봤어요", "자주 써요", DIRECT])
    ai_level_custom = st.text_input("AI 지식을 직접 입력해요", placeholder="예: 학교에서 배웠어요 ...") if ai_level == DIRECT else ""

    ai_experience = st.multiselect("AI로 해본 것 (여러 개 선택 가능)", ["챗GPT", "AI 그림 그리기", "번역", "숙제 도움", "음악 만들기", "없어요", DIRECT])
    ai_experience_custom = st.text_input("AI 경험을 직접 입력해요", placeholder="예: AI로 게임을 만들어봤어요 ...") if DIRECT in ai_experience else ""

    ai_feeling = st.radio("AI에 대한 내 생각", ["신기해요", "신나요", "무서워요", "잘 모르겠어요", "유용할 것 같아요", DIRECT])
    ai_feeling_custom = st.text_input("AI 생각을 직접 입력해요", placeholder="예: 앞으로 잘 쓰고 싶어요 ...") if ai_feeling == DIRECT else ""

    # 내가 하고 싶은 말
    st.markdown("<div class='section-title'>💬 내가 하고 싶은 말!</div>", unsafe_allow_html=True)
    extra_message = st.text_area("자유롭게 써봐요", placeholder="예: 저는 강아지를 좋아해요! 친하게 지내요 :)", height=100)

    st.write("")
    if st.button("✨ 자기소개 만들기!", use_container_width=True):
        if not name.strip():
            st.error("이름을 입력해주세요!")
        else:
            with st.spinner("자기소개를 만들고 있어요... 잠깐만요! 🌟"):
                data = {
                    "name": name.strip(),
                    "grade": grade,
                    "class_num": class_num,
                    "hair_style": resolve(hair_style, hair_style_custom),
                    "hair_color": resolve(hair_color, hair_color_custom),
                    "glasses": resolve(glasses, glasses_custom),
                    "personality": resolve(personality, personality_custom),
                    "hobbies": resolve_multi(hobbies, hobbies_custom),
                    "skills": resolve_multi(skills, skills_custom),
                    "ai_level": resolve(ai_level, ai_level_custom),
                    "ai_experience": resolve_multi(ai_experience, ai_experience_custom),
                    "ai_feeling": resolve(ai_feeling, ai_feeling_custom),
                    "extra_message": extra_message.strip(),
                }
                st.session_state.result = generate_self_intro(data)
                st.session_state.result_label = f"🎉 {name}의 자기소개 카드"
                st.rerun()

    if st.session_state.result:
        st.markdown("---")
        st.markdown(f"### {st.session_state.result_label}")
        st.markdown(f"<div class='card'>{st.session_state.result}</div>", unsafe_allow_html=True)
        st.write("")
        if st.button("🔄 다시 만들기", use_container_width=True):
            st.session_state.result = None
            st.rerun()

# ──────────────────────────────
# 우리 반을 소개할게요
# ──────────────────────────────
elif st.session_state.mode == "class":
    st.markdown("### 🏫 우리 반을 소개할게요")
    if st.button("← 처음으로"):
        st.session_state.mode = None
        st.session_state.result = None
        st.rerun()

    # 기본 정보
    st.markdown("<div class='section-title'>📋 기본 정보</div>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        grade = st.radio("학년", [1, 2, 3, 4, 5, 6], horizontal=True)
    with col2:
        class_num = st.radio("반", [1, 2, 3, 4, 5, 6], horizontal=True)
    teacher = st.text_input("담임 선생님 성함", placeholder="예: 박지수")

    # 반 분위기
    st.markdown("<div class='section-title'>👥 반 친구들</div>", unsafe_allow_html=True)
    atmosphere = st.radio("우리 반 분위기는?", ["활발하고 시끌시끌해요", "조용하고 차분해요", "다양한 친구들이 있어요", "아직 잘 모르겠어요", DIRECT])
    atmosphere_custom = st.text_input("분위기를 직접 입력해요", placeholder="예: 각자 개성이 강해요 ...") if atmosphere == DIRECT else ""

    # 우리 반 규칙
    st.markdown("<div class='section-title'>📜 우리 반 규칙 (여러 개 선택 가능)</div>", unsafe_allow_html=True)
    rules = st.multiselect("우리 반 규칙", ["수업 시간엔 집중해요", "친구를 존중해요", "발표를 열심히 해요", "청소를 함께 해요", "핸드폰은 선생님께 맡겨요", "욕하지 않아요", DIRECT])
    rules_custom = st.text_input("규칙을 직접 입력해요", placeholder="예: 수업 시작 전에 인사해요 ...") if DIRECT in rules else ""

    # 우리 반 재미있는 점
    st.markdown("<div class='section-title'>🎉 우리 반 재미있는 점 (여러 개 선택 가능)</div>", unsafe_allow_html=True)
    fun_facts = st.multiselect("재미있는 점", ["웃긴 친구가 많아요", "다 같이 게임을 해요", "선생님이 재밌어요", "간식 파티를 해요", "생일을 함께 챙겨요", "아직 잘 모르겠어요", DIRECT])
    fun_facts_custom = st.text_input("재미있는 점을 직접 입력해요", placeholder="예: 점심 시간에 같이 놀아요 ...") if DIRECT in fun_facts else ""

    # 반 목표
    st.markdown("<div class='section-title'>🎯 우리 반 목표</div>", unsafe_allow_html=True)
    goal = st.radio("반 목표는?", ["사이좋게 지내기", "열심히 공부하기", "재밌게 보내기", "서로 도우며 성장하기", DIRECT])
    goal_custom = st.text_input("목표를 직접 입력해요", placeholder="예: 전교 1등 하기 ...") if goal == DIRECT else ""

    # 내가 하고 싶은 말
    st.markdown("<div class='section-title'>💬 내가 하고 싶은 말!</div>", unsafe_allow_html=True)
    extra_message = st.text_area("자유롭게 써봐요", placeholder="예: 우리 반이 최고예요! 올해도 잘 부탁드려요 :)", height=100)

    st.write("")
    if st.button("✨ 반 소개 만들기!", use_container_width=True):
        if not teacher.strip():
            st.error("선생님 성함을 입력해주세요!")
        else:
            with st.spinner("반 소개를 만들고 있어요... 잠깐만요! 🌟"):
                data = {
                    "grade": grade,
                    "class_num": class_num,
                    "teacher": teacher.strip(),
                    "atmosphere": resolve(atmosphere, atmosphere_custom),
                    "rules": resolve_multi(rules, rules_custom),
                    "fun_facts": resolve_multi(fun_facts, fun_facts_custom),
                    "goal": resolve(goal, goal_custom),
                    "extra_message": extra_message.strip(),
                }
                st.session_state.result = generate_class_intro(data)
                st.session_state.result_label = f"🎉 {grade}학년 {class_num}반 소개 카드"
                st.rerun()

    if st.session_state.result:
        st.markdown("---")
        st.markdown(f"### {st.session_state.result_label}")
        st.markdown(f"<div class='card'>{st.session_state.result}</div>", unsafe_allow_html=True)
        st.write("")
        if st.button("🔄 다시 만들기", use_container_width=True):
            st.session_state.result = None
            st.rerun()
