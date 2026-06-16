from flask import Flask, request, jsonify, Response, send_file, session
from flask_sqlalchemy import SQLAlchemy
import csv
import os
from io import StringIO
from datetime import date
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__, static_folder="static", static_url_path="")
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:root@127.0.0.1:3306/time_track'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'time-track-secret-key-2026'
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_recycle': 300,
    'pool_pre_ping': True
}
db = SQLAlchemy(app)

# 用户表
class User(db.Model):
    __tablename__ = "user"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(30), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

class Tag(db.Model):
    __tablename__ = "tag"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(30), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    user = db.relationship('User', backref='tags')
    __table_args__ = (db.UniqueConstraint('name', 'user_id', name='_tag_user_unique'),)

class TrackRecord(db.Model):
    __tablename__ = "track_record"
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(200), nullable=False)
    duration = db.Column(db.Integer, nullable=False)
    record_date = db.Column(db.Date, default=date.today)
    tag_id = db.Column(db.Integer, db.ForeignKey('tag.id'))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    tag = db.relationship('Tag', backref='records')
    user = db.relationship('User', backref='records')

# 登录校验装饰器
def login_required(func):
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({"code": 401, "msg": "请先登录"})
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper

@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        if not all([data.get("username"), data.get("password")]):
            return jsonify({"code": 500, "msg": "用户名和密码不能为空"})
        if User.query.filter_by(username=data["username"]).first():
            return jsonify({"code": 500, "msg": "用户名已存在"})
        user = User(
            username=data["username"],
            password=generate_password_hash(data["password"])
        )
        db.session.add(user)
        db.session.commit()
        return jsonify({"code": 200, "msg": "注册成功"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"code": 500, "msg": str(e)})

@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        user = User.query.filter_by(username=data["username"]).first()
        if not user or not check_password_hash(user.password, data["password"]):
            return jsonify({"code": 500, "msg": "用户名或密码错误"})
        session['user_id'] = user.id
        session['username'] = user.username
        return jsonify({"code": 200, "msg": "登录成功", "data": {"username": user.username}})
    except Exception as e:
        return jsonify({"code": 500, "msg": str(e)})

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({"code": 200, "msg": "退出成功"})

@app.route('/api/check_login', methods=['GET'])
def check_login():
    if 'user_id' in session:
        return jsonify({"code": 200, "data": {"username": session['username']}})
    return jsonify({"code": 401, "msg": "未登录"})

@app.route('/api/tag/list', methods=['GET'])
@login_required
def get_tag_list():
    try:
        tags = Tag.query.filter_by(user_id=session['user_id']).all()
        res = [{"id": t.id, "name": t.name} for t in tags]
        return jsonify({"code": 200, "data": res})
    except Exception as e:
        return jsonify({"code": 500, "msg": str(e)})

@app.route('/api/tag/add', methods=['POST'])
@login_required
def add_tag():
    try:
        if request.is_json:
            data = request.get_json()
        else:
            data = request.form
        if not data.get("name"):
            return jsonify({"code": 500, "msg": "标签名称不能为空"})
        if Tag.query.filter_by(name=data["name"], user_id=session['user_id']).first():
            return jsonify({"code": 500, "msg": "该标签已存在"})
        new_tag = Tag(name=data["name"], user_id=session['user_id'])
        db.session.add(new_tag)
        db.session.commit()
        return jsonify({"code": 200, "msg": "添加成功"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"code": 500, "msg": str(e)})

@app.route('/api/record/list', methods=['GET'])
@login_required
def get_record_list():
    try:
        records = TrackRecord.query.filter_by(user_id=session['user_id']).all()
        res = []
        for r in records:
            res.append({
                "id": r.id,
                "content": r.content,
                "duration": r.duration,
                "date": str(r.record_date),
                "tag": {"id": r.tag.id, "name": r.tag.name} if r.tag else None
            })
        return jsonify({"code": 200, "data": res})
    except Exception as e:
        return jsonify({"code": 500, "msg": str(e)})

@app.route('/api/record/add', methods=['POST'])
@login_required
def add_record():
    try:
        data = request.get_json()
        if not all([data.get("content"), data.get("duration"), data.get("tag_id")]):
            return jsonify({"code": 500, "msg": "请完整填写所有内容"})
        rec = TrackRecord(
            content=data["content"],
            duration=data["duration"],
            tag_id=data["tag_id"],
            user_id=session['user_id']
        )
        db.session.add(rec)
        db.session.commit()
        return jsonify({"code": 200, "msg": "记录新增成功"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"code": 500, "msg": str(e)})

@app.route('/api/record/update', methods=['POST', 'PUT'])
@login_required
def update_record():
    try:
        data = request.get_json()
        record = TrackRecord.query.filter_by(id=data["id"], user_id=session['user_id']).first()
        if not record:
            return jsonify({"code": 500, "msg": "记录不存在"})
        if "content" in data:
            record.content = data["content"]
        if "duration" in data:
            record.duration = data["duration"]
        if "tag_id" in data:
            record.tag_id = data["tag_id"]
        db.session.commit()
        return jsonify({"code": 200, "msg": "修改成功"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"code": 500, "msg": str(e)})

@app.route('/api/record/delete', methods=['POST', 'DELETE'])
@login_required
def delete_record():
    try:
        data = request.get_json()
        record = TrackRecord.query.filter_by(id=data["id"], user_id=session['user_id']).first()
        if not record:
            return jsonify({"code": 500, "msg": "记录不存在"})
        db.session.delete(record)
        db.session.commit()
        return jsonify({"code": 200, "msg": "删除成功"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"code": 500, "msg": str(e)})

@app.route('/api/record/export', methods=['GET'])
@login_required
def export_csv():
    output = StringIO()
    output.write('\ufeff')
    writer = csv.writer(output)
    writer.writerow(["ID","内容","时长(分钟)","日期","标签"])
    records = TrackRecord.query.filter_by(user_id=session['user_id']).all()
    for r in records:
        tag_name = r.tag.name if r.tag else ""
        writer.writerow([r.id, r.content, r.duration, r.record_date, tag_name])
    output.seek(0)
    return Response(
        output,
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment;filename="time_record.csv"'}
    )

@app.route("/")
def index():
    html_path = os.path.join(app.static_folder, "index.html")
    return send_file(html_path)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host="127.0.0.1", port=5000)
