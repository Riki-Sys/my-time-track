from flask import Flask, request, jsonify, Response, send_file
from flask_sqlalchemy import SQLAlchemy
import csv
import os
from io import StringIO
from datetime import date

# 核心：Flask托管静态前端文件，同端口无跨域
app = Flask(__name__, static_folder="static", static_url_path="")

# 数据库配置（核对你phpStudy的MySQL密码，默认root）
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:root@127.0.0.1:3306/time_track'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_recycle': 300,
    'pool_pre_ping': True
}
db = SQLAlchemy(app)

# 数据库模型
class Tag(db.Model):
    __tablename__ = "tag"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(30), unique=True, nullable=False)

class TrackRecord(db.Model):
    __tablename__ = "track_record"
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(200), nullable=False)
    duration = db.Column(db.Integer, nullable=False)
    record_date = db.Column(db.Date, default=date.today)
    tag_id = db.Column(db.Integer, db.ForeignKey('tag.id'))
    tag = db.relationship('Tag', backref='records')

# ========== 接口部分（同端口无跨域，不需要OPTIONS预检） ==========
# 1. 获取标签列表
@app.route('/api/tag/list', methods=['GET'])
def get_tag_list():
    try:
        tags = Tag.query.all()
        res = [{"id": t.id, "name": t.name} for t in tags]
        return jsonify({"code": 200, "data": res})
    except Exception as e:
        return jsonify({"code": 500, "msg": str(e)})

# 2. 新增标签（带异常捕获，重复名称/空值都有提示）
@app.route('/api/tag/add', methods=['POST'])
def add_tag():
    try:
        data = request.get_json()
        if not data.get("name"):
            return jsonify({"code": 500, "msg": "标签名称不能为空"})
        new_tag = Tag(name=data["name"])
        db.session.add(new_tag)
        db.session.commit()
        return jsonify({"code": 200, "msg": "添加成功"})
    except Exception as e:
        db.session.rollback()
        if "Duplicate entry" in str(e):
            return jsonify({"code": 500, "msg": "该标签已存在"})
        return jsonify({"code": 500, "msg": str(e)})

# 3. 获取时间记录列表
@app.route('/api/record/list', methods=['GET'])
def get_record_list():
    try:
        records = TrackRecord.query.all()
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

# 4. 新增时间记录
@app.route('/api/record/add', methods=['POST'])
def add_record():
    try:
        data = request.get_json()
        if not all([data.get("content"), data.get("duration"), data.get("tag_id")]):
            return jsonify({"code": 500, "msg": "请完整填写所有内容"})
        rec = TrackRecord(
            content=data["content"],
            duration=data["duration"],
            tag_id=data["tag_id"]
        )
        db.session.add(rec)
        db.session.commit()
        return jsonify({"code": 200, "msg": "记录新增成功"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"code": 500, "msg": str(e)})

# 5. 导出CSV（修复中文乱码）
@app.route('/api/record/export', methods=['GET'])
def export_csv():
    output = StringIO()
    output.write('\ufeff')
    writer = csv.writer(output)
    writer.writerow(["ID","内容","时长(分钟)","日期","标签"])
    records = TrackRecord.query.all()
    for r in records:
        tag_name = r.tag.name if r.tag else ""
        writer.writerow([r.id, r.content, r.duration, r.record_date, tag_name])
    output.seek(0)
    return Response(
        output,
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment;filename="time_record.csv"'}
    )

# 首页路由：直接返回前端页面，无重定向，无跳转
@app.route("/")
def index():
    html_path = os.path.join(app.static_folder, "index.html")
    return send_file(html_path)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host="127.0.0.1", port=5000)