from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import User, FriendRequest

friends = Blueprint('friends', __name__)

@friends.route('/friends')
@login_required
def show():
    my_friends  = current_user.friends.order_by(User.points.desc()).all()
    pending_in  = FriendRequest.query.filter_by(receiver_id=current_user.id, status='pending').all()
    pending_out = FriendRequest.query.filter_by(sender_id=current_user.id,   status='pending').all()
    return render_template('friends.html', my_friends=my_friends,
                           pending_in=pending_in, pending_out=pending_out)

@friends.route('/friends/search')
@login_required
def search():
    q       = request.args.get('q','').strip()
    results = []
    if q:
        results = User.query.filter(User.username.ilike(f'%{q}%'), User.id != current_user.id).limit(10).all()
    return render_template('friends.html',
        my_friends=current_user.friends.all(),
        pending_in=FriendRequest.query.filter_by(receiver_id=current_user.id, status='pending').all(),
        pending_out=FriendRequest.query.filter_by(sender_id=current_user.id, status='pending').all(),
        search_results=results, search_query=q)

@friends.route('/friends/request/<int:user_id>', methods=['POST'])
@login_required
def send_request(user_id):
    if FriendRequest.query.filter_by(sender_id=current_user.id, receiver_id=user_id).first():
        flash('Request already sent.', 'info')
        return redirect(url_for('friends.show'))
    db.session.add(FriendRequest(sender_id=current_user.id, receiver_id=user_id))
    db.session.commit()
    flash('Friend request sent!', 'success')
    return redirect(url_for('friends.show'))

@friends.route('/friends/accept/<int:request_id>', methods=['POST'])
@login_required
def accept_request(request_id):
    fr = FriendRequest.query.get_or_404(request_id)
    if fr.receiver_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('friends.show'))
    fr.status = 'accepted'
    sender = User.query.get(fr.sender_id)
    current_user.friends.append(sender)
    sender.friends.append(current_user)
    db.session.commit()
    flash(f'You and {sender.username} are now friends! 🎉', 'success')
    return redirect(url_for('friends.show'))

@friends.route('/friends/reject/<int:request_id>', methods=['POST'])
@login_required
def reject_request(request_id):
    fr = FriendRequest.query.get_or_404(request_id)
    if fr.receiver_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('friends.show'))
    fr.status = 'rejected'
    db.session.commit()
    flash('Request rejected.', 'info')
    return redirect(url_for('friends.show'))

@friends.route('/friends/remove/<int:friend_id>', methods=['POST'])
@login_required
def remove_friend(friend_id):
    friend = User.query.get_or_404(friend_id)
    current_user.friends.remove(friend)
    friend.friends.remove(current_user)
    db.session.commit()
    flash(f'{friend.username} removed.', 'info')
    return redirect(url_for('friends.show'))