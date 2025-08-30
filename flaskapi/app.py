from flask import Flask, jsonify
import psycopg2
import os
import json
from psycopg2.extras import RealDictCursor
import config
from collections import defaultdict
from flask import Flask, Response, jsonify, render_template, request, send_file
import recommendation
#import bi_lstm

#import cnn

import requests
import requests as req
from flask_cors import CORS, cross_origin



app = Flask(__name__)
CORS(app, origins=['http://localhost:4200'])


def get_db_connection():
    conn = psycopg2.connect(
        dbname=config.DATABASE['dbname'],
        user=config.DATABASE['user'],
        password=config.DATABASE['password'],
        host=config.DATABASE['host'],
        port=config.DATABASE['port']
    )
    return conn

@app.route('/data', methods=['GET'])
def get_data():
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute('SELECT id,category_id, question FROM asmt.ques_dtl')
    data = cursor.fetchall()
    merged_data=merge_que_ids(data)
    with open(os.path.join(os.path.dirname(__file__), "resp.json"), "w", encoding='utf-8') as file:
        json.dump(merged_data, file, ensure_ascii=False, indent=4)

    cursor.close()
    conn.close()
    return jsonify(merged_data)

def merge_que_ids(data):
    grouped_data = defaultdict(list)

    # Group que_id by category_id
    for item in data:
        grouped_data[item['category_id']].append(item['id'])

    # Convert lists to comma-separated strings
    merged_data = [{"category_id": category_id, "id": ", ".join(map(str, id))} for category_id, id in grouped_data.items()]

    return merged_data

@app.route('/recommendItems/<items>', methods=["GET", "OPTIONS"])
def recommend_items(items):
    train = request.args.get('train')
    output = recommendation.recommend_items(items, 15, train)
   

    res_json = json.dumps(output)
    return Response(res_json, mimetype='application/json')


if __name__ == '__main__':
    app.run(debug=True)
