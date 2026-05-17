import os
from datetime import datetime
from flask import Flask, render_template, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///accessmap.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


class Barrier(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    lat = db.Column(db.Float, nullable=False)
    lng = db.Column(db.Float, nullable=False)
    name = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=True)
    severity = db.Column(db.Integer, nullable=False, default=3)  # 1-5
    status = db.Column(db.String(20), nullable=False, default='reported')  # reported, claimed, fixed
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    photo_url = db.Column(db.String(500), nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'lat': self.lat,
            'lng': self.lng,
            'name': self.name,
            'category': self.category,
            'description': self.description,
            'severity': self.severity,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'photo_url': self.photo_url
        }


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/points')
def get_points():
    barriers = Barrier.query.order_by(Barrier.created_at.desc()).all()
    return jsonify([b.to_dict() for b in barriers])


@app.route('/api/points', methods=['POST'])
def add_point():
    data = request.get_json()
    required = ['lat', 'lng', 'name', 'category', 'severity']
    if not all(k in data for k in required):
        return jsonify({'error': 'Missing required fields'}), 400
    try:
        barrier = Barrier(
            lat=float(data['lat']),
            lng=float(data['lng']),
            name=data['name'],
            category=data['category'],
            description=data.get('description', ''),
            severity=int(data['severity']),
            status='reported',
            photo_url=data.get('photo_url', None)
        )
        db.session.add(barrier)
        db.session.commit()
        return jsonify(barrier.to_dict()), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/points/<int:id>/status', methods=['PUT'])
def update_status(id):
    barrier = Barrier.query.get_or_404(id)
    data = request.get_json()
    new_status = data.get('status')
    if new_status not in ('claimed', 'fixed'):
        return jsonify({'error': 'Invalid status'}), 400
    barrier.status = new_status
    db.session.commit()
    return jsonify(barrier.to_dict())


def seed_data():
    if Barrier.query.count() == 0:
        sample = [
            {'lat': 39.9526, 'lng': -75.1652, 'name': 'Broken elevator in Fisher Fine Arts', 'category': 'Elevator', 'description': 'Elevator out of service since last week. No alternative accessible route announced.', 'severity': 5, 'status': 'reported'},
            {'lat': 39.9535, 'lng': -75.1630, 'name': 'Missing ramp at College Hall entrance', 'category': 'Ramp', 'description': 'No curb cut, wheelchair users must go around via construction zone.', 'severity': 4, 'status': 'reported'},
            {'lat': 39.9520, 'lng': -75.1668, 'name': 'Inaccessible bathroom in Van Pelt Library', 'category': 'Bathroom', 'description': 'No grab bars, stall too narrow for wheelchair. Only one accessible stall on floor 2.', 'severity': 3, 'status': 'claimed'},
            {'lat': 39.9510, 'lng': -75.1675, 'name': 'Poor lighting on Locust Walk near 34th St', 'category': 'Lighting', 'description': 'Streetlights out; pathway very dark at night. Trip hazard.', 'severity': 2, 'status': 'reported'},
            {'lat': 39.9540, 'lng': -75.1645, 'name': 'Construction blocking sidewalk at Hamilton Walk', 'category': 'Construction', 'description': 'Sidewalk closed without alternate accessible detour. Detour signage missing.', 'severity': 4, 'status': 'fixed'},
            {'lat': 39.9515, 'lng': -75.1620, 'name': 'Cracked pathway near Smith Hall', 'category': 'Pathway', 'description': 'Large cracks in concrete, difficult for wheelchair and walker users.', 'severity': 3, 'status': 'reported'},
            {'lat': 39.9532, 'lng': -75.1610, 'name': 'Automatic door malfunction at Penn Bookstore', 'category': 'Door', 'description': 'ADA door button not working; door heavy to open manually.', 'severity': 2, 'status': 'reported'},
        ]
        for s in sample:
            b = Barrier(**s, created_at=datetime.utcnow())
            db.session.add(b)
        db.session.commit()


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        seed_data()
    app.run(debug=True)
# nudge
# tweak
# recheck this
# not sure why
