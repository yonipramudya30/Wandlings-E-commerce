from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib.auth.models import User
import json
from .models import Message

@login_required
def get_messages(request):
    if request.user.is_staff:
        return JsonResponse({'error': 'Admin uses different endpoint'}, status=400)
        
    admin = User.objects.filter(is_staff=True).first()
    if not admin:
        return JsonResponse({'messages': []})
        
    messages = Message.objects.filter(
        sender__in=[request.user, admin],
        receiver__in=[request.user, admin]
    ).order_by('timestamp')
    
    data = []
    for m in messages:
        data.append({
            'content': m.content,
            'is_self': m.sender == request.user,
            'timestamp': m.timestamp.strftime('%Y-%m-%d %H:%M:%S')
        })
    return JsonResponse({'messages': data})

@login_required
def send_message(request):
    if request.method == 'POST':
        try:
            body = json.loads(request.body)
            content = body.get('content')
            if content and not request.user.is_staff:
                admin = User.objects.filter(is_staff=True).first()
                if admin:
                    Message.objects.create(sender=request.user, receiver=admin, content=content)
                    return JsonResponse({'status': 'ok'})
        except:
            pass
    return JsonResponse({'status': 'error'}, status=400)

@login_required
def admin_chat_list(request):
    if not request.user.is_staff:
        return redirect('home')
    # Get users who have sent messages
    users = User.objects.filter(sent_messages__receiver=request.user).distinct()
    return render(request, 'chat/admin_chat_list.html', {'users': users})

@login_required
def admin_chat_detail(request, user_id):
    if not request.user.is_staff:
        return redirect('home')
    chat_user = get_object_or_404(User, id=user_id)
    return render(request, 'chat/admin_chat_detail.html', {'chat_user': chat_user})

@login_required
def admin_get_messages(request, user_id):
    if not request.user.is_staff:
        return JsonResponse({'error': 'Unauthorized'}, status=401)
        
    chat_user = get_object_or_404(User, id=user_id)
    messages = Message.objects.filter(
        sender__in=[request.user, chat_user],
        receiver__in=[request.user, chat_user]
    ).order_by('timestamp')
    
    data = []
    for m in messages:
        data.append({
            'content': m.content,
            'is_self': m.sender == request.user,
            'timestamp': m.timestamp.strftime('%Y-%m-%d %H:%M:%S')
        })
    return JsonResponse({'messages': data})

@login_required
def admin_send_message(request, user_id):
    if not request.user.is_staff:
        return JsonResponse({'error': 'Unauthorized'}, status=401)
        
    if request.method == 'POST':
        try:
            body = json.loads(request.body)
            content = body.get('content')
            chat_user = get_object_or_404(User, id=user_id)
            if content:
                Message.objects.create(sender=request.user, receiver=chat_user, content=content)
                return JsonResponse({'status': 'ok'})
        except:
            pass
    return JsonResponse({'status': 'error'}, status=400)
