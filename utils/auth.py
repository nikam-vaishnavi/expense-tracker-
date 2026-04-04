from utils.db import connect
def register_user(u,p):
    conn=connect()
    conn.execute("INSERT INTO users VALUES (?,?)",(u,p))
    conn.commit()
def login_user(u,p):
    conn=connect()
    cur=conn.cursor()
    cur.execute("SELECT * FROM users WHERE username=? AND password=?",(u,p))
    return cur.fetchone()
