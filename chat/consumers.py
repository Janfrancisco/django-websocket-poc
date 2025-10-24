import json
from channels.generic.websocket import AsyncWebsocketConsumer
from datetime import datetime

# Armazena mensagens em memória
messages_storage = []

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_name = 'public_chat'
        self.room_group_name = f'chat_{self.room_name}'
        
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        data = json.loads(text_data)
        message = data['message']
        username = data['username']
        timestamp = datetime.now().strftime('%H:%M')
        
        # Salva em memória
        messages_storage.append({
            'username': username,
            'message': message,
            'timestamp': timestamp
        })
        
        # Mantém apenas as últimas 50 mensagens
        if len(messages_storage) > 50:
            messages_storage.pop(0)
        
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': message,
                'username': username,
                'timestamp': timestamp
            }
        )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'message': event['message'],
            'username': event['username'],
            'timestamp': event['timestamp']
        }))