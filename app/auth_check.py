from werkzeug.security import check_password_hash
import pymysql

def verify_login_with_db(username, password):
    conn = pymysql.connect(
        host=
        user=
        password=
        database='users',
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor,
    )

    try:
        # conn은 위에서 DB와 연결한 객체이다. 이 DB에 쿼리를 통해 데이터를 요청한다.
        with conn.cursor() as cur:
            cur.execute("SELECT id, username, password_hash FROM users WHERE username=%s", (username,),
            )
            user = cur.fetchone()
    finally:
        conn.close()

    if user is None or not check_password_hash(user['password_hash'], password):
        return None
    return user