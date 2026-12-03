"""마법사의 서재 시나리오. 퍼즐이나 사물을 바꾸려면 이 파일을 수정하고 escape.db를 지우세요."""
from sqlalchemy.orm import Session

from .models import GameObject, Item, Puzzle, Theme

ITEMS = [
    ("silver_key", "은 열쇠", "🗝️", "초승달 문양이 새겨진 작은 열쇠. 약장에 맞을 것 같다."),
    ("crystal_lens", "수정 렌즈", "🔍", "들여다보면 보이지 않던 글씨가 떠오른다."),
    ("rune_tablet", "룬 석판", "🪨", "'R S H Q' 네 글자가 희미하게 빛난다."),
]

# key, 순서, 제목, 문제, 정답, 필요 아이템, 보상, 성공 문구, 단계별 힌트
PUZZLES = [
    ("drawer", 1, "잠긴 서랍", "서랍에 네 자리 숫자 자물쇠가 걸려 있다.", "7532", None, "silver_key",
     "딸깍! 서랍 안에서 은 열쇠를 발견했다.",
     ["책상 주변과 벽을 함께 살펴보세요.",
      "쪽지는 '순서'를, 별자리 지도는 '숫자'를 알려줍니다.",
      "쪽지에 적힌 동물 순서대로, 지도에서 각 별자리의 별 개수를 세어 이으세요."]),
    ("cabinet", 2, "연금술 약장", "약병 다섯 개의 글자를 올바른 순서로 맞춰야 한다. (영문 5글자)", "LUMEN",
     "silver_key", "crystal_lens", "약병이 빛나며 숨은 칸이 열렸다. 수정 렌즈를 얻었다.",
     ["연금술 노트에 순서의 기준이 있습니다.",
      "비 갠 뒤 하늘에 뜨는 것의 색 순서를 떠올려 보세요.",
      "빨강부터 보라까지, 약병의 색을 차례로 놓고 라벨 글자를 읽으세요."]),
    ("grimoire", 3, "봉인된 마법서",
     "렌즈를 대자 글씨가 떠오른다.\n\"나는 먹을수록 자라지만, 물을 마시면 죽는다. 나는 무엇인가?\" (한 글자)",
     "불", "crystal_lens", "rune_tablet", "마법서가 펼쳐지며 룬 석판이 떨어졌다.",
     ["살아 있는 생물이 아닐 수도 있습니다.",
      "장작을 '먹고' 커지는 것을 생각해 보세요.",
      "벽난로 안에서 타오르는 것입니다."]),
    ("door", 4, "마법의 문", "문이 묻는다. \"숨겨진 주문을 말하라.\" (영문 4글자)", "OPEN",
     "rune_tablet", None, "문이 천천히 열린다. 서재에서 탈출했다!",
     ["룬 석판의 글자는 그대로 읽는 것이 아닙니다.",
      "책장의 메모가 글자를 숨긴 방법을 알려줍니다.",
      "석판의 각 글자를 알파벳에서 세 칸 앞 글자로 바꾸세요."]),
]

# key, 이름, 아이콘, x, y, 설명, 연결 퍼즐
OBJECTS = [
    ("star_map", "별자리 지도", "🌌", 24, 22,
     "별자리 네 개가 그려져 있다.\n백조 ★★★★★\n여우 ★★\n용 ★★★★★★★\n뱀 ★★★", None),
    ("note", "구겨진 쪽지", "📜", 40, 76,
     "\"밤하늘은 이 순서로 읽어라.\n용 → 백조 → 뱀 → 여우\"", None),
    ("desk", "책상 서랍", "🗄️", 24, 66, "낡은 참나무 책상. 서랍이 잠겨 있다.", "drawer"),
    ("alchemy_note", "연금술 노트", "📓", 58, 74,
     "\"비 갠 하늘의 다리를 따라 병을 세워라.\"\n파랑 E · 빨강 L · 보라 N · 노랑 U · 초록 M", None),
    ("cabinet_obj", "연금술 약장", "⚗️", 74, 54, "색색의 약병이 든 유리 약장.", "cabinet"),
    ("lectern", "마법서", "📕", 50, 52, "독서대 위의 두꺼운 책. 책장이 텅 비어 보인다.", "grimoire"),
    ("bookshelf", "책장", "📚", 74, 20,
     "책 사이에 메모가 꽂혀 있다.\n\"나는 모든 글자를 세 걸음 뒤로 밀어 숨겼다. (A는 D가 된다)\"", None),
    ("door_obj", "문", "🚪", 91, 62, "손잡이가 없는 육중한 문.", "door"),
]


def seed(db: Session) -> None:
    if db.get(Theme, 1):
        return
    db.add(Theme(id=1, name="마법사의 서재", time_limit=20 * 60,
                 intro="대마법사 알드릭의 서재에 갇혔다. 모래시계가 다 떨어지기 전에 봉인을 풀고 탈출하라."))
    db.flush()
    db.add_all(Item(key=k, name=n, icon=i, description=d) for k, n, i, d in ITEMS)
    db.flush()
    db.add_all(
        Puzzle(key=k, theme_id=1, order=o, title=t, prompt=p, answer=a, required_item=req,
               reward_item=rew, success_message=s, hints=h)
        for k, o, t, p, a, req, rew, s, h in PUZZLES
    )
    db.flush()
    db.add_all(
        GameObject(key=k, theme_id=1, name=n, icon=i, x=x, y=y, description=d, puzzle_key=p)
        for k, n, i, x, y, d, p in OBJECTS
    )
    db.commit()
