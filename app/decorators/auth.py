from ..session_store import session_table
from flask import request, redirect, flash, url_for
from functools import wraps
from datetime import datetime
from flask import g

# 클라이언트에게서 받은 쿠키를 읽고 유효한 세션이면 조건통과
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        session_id = request.cookies.get('session_id')
        record = session_table.get(session_id) if session_id else None

        if not record:
            flash('접근하려면 로그인을 하십시오.')
            return redirect(url_for('auth.sign_in_page'))

        # 내가 받아온 쿠키레코드의 만료일
        expires_at = datetime.strptime(record['expires_at'], '%Y-%m-%d %H:%M:%S')
        if datetime.now() >= expires_at:
            session_table.pop(session_id, None)
            flash('쿠키가 만료되었습니다. 다시 로그인 하십시오')
            return redirect(url_for('auth.sign_in_page'))

        # 유효한 세션의 사용자 정보를 현재 요청 컨텍스트에 저장
        g.current_user_id = record['user_id']
        g.session_record = record
        return f(*args, **kwargs)

    return decorated_function

# 쿠키로부터 세션id를 가져오고 기간만료된 쿠키면 세션삭제
def get_valid_session():
    """쿠키의 세션id를 """
    sid = request.cookies.get("session_id")

    # 쿠키가 없거나 쿠키에 session_id 필드가 없는 경우(포맷이 우리 사이트와 안 맞는 타사이트의 쿠키일 수 있음)
    if not sid:
        return None

    # 쿠키에 session_id 정보는 있었으나 세션테이블에 없는 경우 -> 이 쿠키는 유효하지 않음
    record = session_table.get(sid)
    if not record:
        return None

    # 세션id도 일치하여 레코드를 불러왔으나 기간만료인 안타까운 상황
    expires_at = datetime.strptime(record['expires_at'], '%Y-%m-%d %H:%M:%S')
    if expires_at and datetime.now() > expires_at:
        # 기간만료이므로 세션테이블에서 세션제거, 외부에서 이미 처리했으면 None
        session_table.pop(sid, None)
        return None

    # 쿠키가 존재하므로 세션테이블의 레코드를 반환
    return record

# 이미 로그인한 유저(쿠키와 세션이 유효)라면 main으로 리디렉션
def guest_only(redirect_endpoint="main.index"):
    """로그인 상태입니다."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if get_valid_session() is not None:
                flash('이미 로그인한 상태입니다')
                return redirect(url_for(redirect_endpoint))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# 이미 로그인 된 경우 로그인이 되었다는 반환값을 넘기기 위한 뷰함수
def inject_auth_status():
    valid_session = get_valid_session()
    return {
        "is_logged_in": valid_session is not None,
        "current_session": valid_session,
    }