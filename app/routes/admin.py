from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Feedback, User

admin = Blueprint('admin', __name__)

@admin.route('/feedback', methods=['GET', 'POST'])
@login_required
def feedback():
    if request.method == 'POST':
        fb = Feedback(
            user_id=current_user.id,
            name=request.form.get('name', current_user.username),
            email=request.form.get('email', current_user.email),
            category=request.form.get('category','general'),
            message=request.form.get('message',''),
            rating=request.form.get('rating', type=int),
        )
        db.session.add(fb)
        db.session.commit()
        flash('Thank you for your feedback! 💙', 'success')
        return redirect(url_for('dashboard.home'))
    return render_template('feedback.html')

@admin.route('/admin/feedback')
@login_required
def admin_feedback():
    # Simple admin check - first registered user is admin
    if current_user.id != 1:
        flash('Admin access only.', 'danger')
        return redirect(url_for('dashboard.home'))
    feedbacks = Feedback.query.order_by(Feedback.created_at.desc()).all()
    unread    = Feedback.query.filter_by(is_read=False).count()
    return render_template('admin_feedback.html', feedbacks=feedbacks, unread=unread)

@admin.route('/admin/feedback/read/<int:fb_id>', methods=['POST'])
@login_required
def mark_read(fb_id):
    if current_user.id != 1:
        flash('Admin access only.', 'danger')
        return redirect(url_for('dashboard.home'))
    fb = Feedback.query.get_or_404(fb_id)
    fb.is_read = True
    db.session.commit()
    return redirect(url_for('admin.admin_feedback'))