import json
from flask import request, jsonify
from auth import admin_required, get_current_user
from db import query, execute
from get_smallEventsReport import Report
from utils import json_sanitize


def register_admin_routes(app):
    """Register all admin routes with the Flask app"""
    
    @app.route('/api/admin/users', methods=['GET'])
    @admin_required
    def list_users():
        """List all users (admin only)"""
        rows = query('SELECT id, username, team_id, is_admin FROM users ORDER BY id')
        return jsonify(rows)

    @app.route('/api/admin/users', methods=['POST'])
    @admin_required
    def create_user():
        """Create a new user (admin only)"""
        from auth import create_user_account
        
        data = request.get_json() or {}
        username = data.get('username')
        password = data.get('password')
        team_id = data.get('team_id')
        is_admin = data.get('is_admin', False)
        
        if not username or not password:
            return jsonify({'msg': 'username/password required'}), 400
        
        success, message = create_user_account(username, password, team_id, is_admin)
        if success:
            return jsonify({'msg': message}), 201
        else:
            return jsonify({'msg': message}), 400

    @app.route('/api/admin/users/<int:user_id>', methods=['PUT'])
    @admin_required
    def update_user(user_id):
        """Update user (admin only)"""
        data = request.get_json() or {}
        team_id = data.get('team_id')
        is_admin = data.get('is_admin')
        
        if team_id is None and is_admin is None:
            return jsonify({'msg': 'nothing to update'}), 400
        
        if team_id is not None:
            from auth import validate_team_id
            is_valid, result = validate_team_id(team_id)
            if not is_valid:
                return jsonify({'msg': result}), 400
            team_id = result
            execute('UPDATE users SET team_id=%s WHERE id=%s', (team_id, user_id))
        
        if is_admin is not None:
            execute('UPDATE users SET is_admin=%s WHERE id=%s', (is_admin, user_id))
        
        return jsonify({'msg': 'updated'})

    @app.route('/api/admin/users/<int:user_id>', methods=['DELETE'])
    @admin_required
    def delete_user(user_id):
        """Delete user (admin only)"""
        execute('DELETE FROM users WHERE id=%s', (user_id,))
        return jsonify({'msg': 'deleted'})

    @app.route('/api/admin/run-report', methods=['POST'])
    @admin_required
    def run_report():
        """Generate and store a new report (admin only)"""
        try:
            print("Starting report generation...")
            data = request.get_json() or {}
            
            print("Initializing Report class...")
            report_instance = Report(choice=4)
            
            print("Generating report (this may take 2-5 minutes)...")
            report = report_instance.generate_report()
            print("Report generation completed successfully")
            print("report", report)
            # sanitize NaN/inf for proper JSON storage
            print("Sanitizing report data...")
            report = json_sanitize(report)

            identity = get_current_user()
            created_by = identity.get('id')

            print("Storing report in database...")
            # store with team_id = NULL (admin will assign later)
            execute('INSERT INTO reports (team_id, report_json, created_by) VALUES (%s, %s, %s)', 
                   (None, json.dumps(report), created_by))

            # return the stored row for convenience (id + summary)
            row = query('SELECT id, created_at FROM reports ORDER BY created_at DESC LIMIT 1', one=True)
            print(f"Report stored successfully with ID: {row['id']}")
            
            return jsonify({
                'msg': 'report generated and stored successfully', 
                'report_id': row['id'], 
                'created_at': row['created_at'], 
                'preview': report
            }), 201
            
        except Exception as e:
            print(f"Error generating report: {str(e)}")
            import traceback
            traceback.print_exc()
            return jsonify({
                'msg': f'Report generation failed: {str(e)}'
            }), 500

    @app.route('/api/admin/reports', methods=['GET'])
    @admin_required
    def list_reports():
        """List all reports (admin only)"""
        rows = query('''
            SELECT id, team_id, created_at
            FROM reports
            ORDER BY created_at DESC
            LIMIT 200
        ''')
        return jsonify(rows)

    @app.route('/api/admin/reports/<int:report_id>', methods=['GET'])
    @admin_required
    def get_report_by_id(report_id):
        """Get specific report by ID (admin only)"""
        row = query('SELECT id, team_id, report_json, created_at FROM reports WHERE id=%s', 
                   (report_id,), one=True)
        if not row:
            return jsonify({'msg': 'not found'}), 404
        return jsonify(row)

    @app.route('/api/admin/assign-report', methods=['POST'])
    @admin_required
    def assign_report():
        """Assign report to a team (admin only)"""
        data = request.get_json() or {}
        report_id = data.get('report_id')
        team_id = data.get('team_id')  # must be 1 or 2

        if not report_id or team_id not in (1, 2):
            return jsonify({'msg': 'report_id and team_id (1 or 2) required'}), 400

        # Ensure report exists
        row = query('SELECT id FROM reports WHERE id=%s', (report_id,), one=True)
        if not row:
            return jsonify({'msg': 'report not found'}), 404

        execute('UPDATE reports SET team_id=%s WHERE id=%s', (team_id, report_id))
        return jsonify({'msg': 'assigned', 'report_id': report_id, 'team_id': team_id})
