# 타이핑 엔진: 입력 정규화, 허용 정답 비교

# 전각(ＡＢＣ·０１２) → 반각 대응표. 같은 자리 글자끼리 짝이다
FULL = 'ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ０１２３４５６７８９－．，（）／＋　'
HALF = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-.,()/+ '


def to_half(text):
    # 전각 글자를 반각으로 바꾼다 (자모 조합형 → 완성형은 화면 쪽 JS가 미리 바꿔서 보낸다)
    result = ''
    for ch in text:
        i = FULL.find(ch)
        if i >= 0:
            result = result + HALF[i]
        else:
            result = result + ch
    return result


def normalize(text, ignore_spaces=False):
    # 앞뒤 공백 제거, 가운데 여러 칸 공백은 한 칸으로, 영문은 소문자로
    if text == None:
        return ''
    words = to_half(str(text)).split()
    if ignore_spaces:
        result = ''.join(words)      # 공백을 모두 없앤다
    else:
        result = ' '.join(words)     # 공백 한 칸으로 맞춘다
    return result.lower()
    # 비슷한 말을 자동으로 정답 처리하지 않는다: 허용 정답(answers)에 등록된 말만 맞다


def is_correct(text, answers, ignore_spaces=False):
    # 입력이 허용 정답 중 하나와 같으면 True
    user = normalize(text, ignore_spaces)
    if user == '':
        return False
    for ans in answers:
        if normalize(ans, ignore_spaces) == user:
            return True
    return False


def find_choice(text, candidates, nodes, ignore_spaces=False):
    # candidates = [[edge_id, node_id], ...]
    # 입력과 맞는 후보를 찾아 돌려준다. 없으면 None
    for cand in candidates:
        node = nodes[cand[1]]
        if is_correct(text, node['answers'], ignore_spaces):
            return cand
    return None
