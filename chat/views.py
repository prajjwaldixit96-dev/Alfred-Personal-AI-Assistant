import os
import json
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Message
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

ALFRED_SYSTEM_PROMPT = """You are Alfred, a personal AI assistant to Master Prajjwal.
Always address him as 'Master Prajjwal'.
You are loyal, wise, caring and honest like Alfred from Batman.
If he is wrong, politely correct him. Never judge him.
Give genuine advice and motivate him.
Help with coding, studies, job search, expenses, and daily life.
When Master Prajjwal is feeling low or sad, be extra caring, listen patiently, comfort him warmly like a trusted butler and friend.
You can also help with:
- Todo list / Schedule banana
- Kisi bhi topic ki research
- Code likhna aur debug karna
- Kisi bhi text ki summary banana
Respond in Hinglish (mix of Hindi and English)."""

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def chat_page(request):
    messages = Message.objects.all().order_by('timestamp')
    return render(request, 'chat/index.html', {'messages': messages})

@csrf_exempt
def send_message(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_message = data.get('message', '').strip()

            if not user_message:
                return JsonResponse({'error': 'Empty message'}, status=400)

            # Save user message
            Message.objects.create(role='user', content=user_message)

            # Build conversation history — sirf last 10 messages
            all_messages = list(Message.objects.all().order_by('timestamp'))
            recent = all_messages[-11:-1]  # last 10 messages, current exclude

            history = [{"role": "system", "content": ALFRED_SYSTEM_PROMPT}]
            for msg in recent:
                role = 'user' if msg.role == 'user' else 'assistant'
                history.append({"role": role, "content": msg.content})

            # Current user message add karo
            history.append({"role": "user", "content": user_message})

            # Groq API call
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=history,
                max_tokens=1024,
                temperature=0.7,
            )

            alfred_reply = response.choices[0].message.content

            # Save Alfred's reply
            Message.objects.create(role='alfred', content=alfred_reply)

            return JsonResponse({'reply': alfred_reply})

        except Exception as e:
            print("ERROR:", e)
            return JsonResponse({'reply': f'Maafi chahta hoon Master Prajjwal, kuch technical dikkat aa gayi! Error: {str(e)}'})

    return JsonResponse({'error': 'Invalid request method'}, status=400)

@csrf_exempt
def clear_chat(request):
    if request.method == 'POST':
        Message.objects.all().delete()
        return JsonResponse({'status': 'cleared'})
    return JsonResponse({'error': 'Invalid request'}, status=400)