from flask import Flask, render_template, abort
from database.connection import get_connection

app = Flask(__name__)

@app.route("/generate_cv/<int:user_id>")
def generate_cv(user_id):
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        query = """
            SELECT u.full_name, u.email, u.phone_no, u.role, om.position, o.org_name, e.title, e.event_date, e.venue, e.description
            FROM "Users" u
            JOIN "Organization_Members" om ON u.user_id = om.user_id
            JOIN "Organizations" o ON om.org_id = o.org_id
            JOIN "Events" e ON o.org_id = e.org_id
            WHERE u.user_id = %s
            ORDER BY e.event_date DESC;
        """
        cur.execute(query, (user_id,))
        records = cur.fetchall()
        if not records:
            return f"<h3>No matching activity records found for User ID {user_id}. Make sure the tables are populated!</h3>", 404
        user_profile = {"full_name": records[0][0], "email": records[0][1], "phone_no": records[0][2], "role": records[0][3]}
        experiences = []
        for row in records:
            experiences.append({"position": row[4], "org_name": row[5], "event_title": row[6], "event_date": str(row[7]), "venue": row[8], "event_description": row[9]})
        return render_template("cv_template.html", profile=user_profile, experiences=experiences)
    except Exception as e:
        print(f"Database error during CV generation: {e}")
        abort(500)
    finally:
        if cur: cur.close()
        if conn: conn.close()

if __name__ == "__main__":
    app.run(debug=True)
