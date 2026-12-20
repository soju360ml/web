from flask import Blueprint, render_template, url_for
from flask import request
from flask import redirect

from ..auth_check import verify_login_with_db
from flask import flash

bp = Blueprint('auth', __name__, url_prefix='/')

from ..decorators import login_required

from ..session_store import session_table

from ..decorators import guest_only

@bp.route('', methods=['GET'])
@guest_only(redirect_endpoint="main.index")
def sign_in_page():
    return render_template('auth/sign_in_page.html', message='auth')

@bp.route('', methods=['POST'])
def sign_in():
    data = request.get_json(silent=True) or request.form
    user_id = (data.get('id') or '').strip()
    pw = data.get('pw')

    user = verify_login_with_db(user_id, pw)
    if user is None:
        flash('id or pw is not correct.')
        return redirect(url_for('auth.sign_in_page'))

    print('로그인 성공')

    # 세션키는 추정 불가한 난수여야 한다.
    # 1. 세션키(세션id) 생성
    import secrets
    session_id = secrets.token_urlsafe(32)  # 약 43자의 랜덤스트링
    print(f'세션id: {session_id}')

    from datetime import datetime
    from datetime import timedelta
    # 세션의 만료시간에 대한 정보를 보유할 시간정보객체를 생성한다.
    now = datetime.now()
    expires_at = now + timedelta(hours=24)

    # 2. user_id와 세션id를 결합하여 만료시간을 포함한 세션을 생성한다
    record = {
        'session_id': session_id,
        'user_id': user_id,
        'created_at': now.strftime('%Y-%m-%d %H:%M:%S'),
        'expires_at': expires_at.strftime('%Y-%m-%d %H:%M:%S')
    }

    # 3. 이 레코드를 세션 테이블에 저장(#table_add)
    session_table[session_id] = record

    # 4. 응답객체 resp 생성
    from flask import make_response
    resp = make_response(redirect(url_for("main.index")))

    # 5. 응답객체 resp에 set_cookie 헤더 포함
    resp.set_cookie('session_id',
                    session_id,
                    httponly=True,
                    secure=True,
                    max_age=60 * 60 * 24)

    flash('로그인 성공')
    return resp

@bp.route("/sessions", methods=["GET"])
@login_required
def list_sessions():
    # 현재 저장된 세션 테이블 전체 확인용
    return {"sessions": session_table}

from flask import make_response
# 로그아웃
@bp.route("/logout", methods=["POST", "GET"])
def logout():
    sid = request.cookies.get("session_id")
    if sid:
        session_table.pop(sid, None)

    resp = make_response(redirect(url_for("auth.sign_in")))  # 
    resp.delete_cookie("session_id", path="/")
    return resp