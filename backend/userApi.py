import json
from flask import request, jsonify
from flask_jwt_extended import jwt_required
from auth import get_current_user
from db import query


def register_user_routes(app):
    """Register all user routes with the Flask app"""
    
    @app.route('/api/report', methods=['GET'])
    @jwt_required()
    def get_report():
        """Get report for current user based on their team assignment"""
        identity = get_current_user()
        is_admin = bool(identity.get('is_admin'))

        # Admins see full latest unassigned (or pass ?team_id=1/2 to preview per team)
        team_id_param = request.args.get('team_id', type=int)

        if is_admin:
            # Prefer explicit team preview if provided, else latest unassigned, else latest any
            if team_id_param in (1, 2):
                rows = query('SELECT id, team_id, report_json, created_at FROM reports WHERE team_id=%s ORDER BY created_at DESC LIMIT 1', (team_id_param,))
            else:
                rows = query('SELECT id, team_id, report_json, created_at FROM reports WHERE team_id IS NULL ORDER BY created_at DESC LIMIT 1')
                if not rows:
                    rows = query('SELECT id, team_id, report_json, created_at FROM reports ORDER BY created_at DESC LIMIT 1')
            if not rows:
                return jsonify({'msg': 'no reports yet'}), 404
            return jsonify(rows[0]['report_json'])

        # Non-admins must have a team and only get latest stored report for their team
        team_id = identity.get('team_id')
        if not team_id:
            return jsonify({'msg': 'user has no team assigned'}), 403

        rows = query('SELECT report_json FROM reports WHERE team_id=%s ORDER BY created_at DESC LIMIT 1', (team_id,))
        if not rows:
            return jsonify({'msg': 'no report assigned to your team yet'}), 404
        return jsonify(rows[0]['report_json'])
