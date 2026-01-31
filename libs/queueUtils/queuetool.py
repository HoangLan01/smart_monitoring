from libs.queueUtils.rabbitmq import Consumer, Publisher
from libs.queueUtils.config_queue import Config
import json
import pika

class QueueUtils():
    def __init__(self, queue_name = None):
        self.connection = None
        self.credentials = None
        self.channel = None
        self.queue_name = None
        self.error = None
        try:
            self.credentials = pika.PlainCredentials(Config.RABBITMQ_USERNAME, Config.RABBITMQ_PASSWORD)
            self.parameters = pika.ConnectionParameters(host=Config.RABBITMQ_HOST, port=Config.RABBITMQ_PORT, credentials=self.credentials)
            self.connection = pika.BlockingConnection(parameters=self.parameters)
            self.channel = self.connection.channel()
            self.queue_name = queue_name
        except Exception as e:
            self.connection = None
            if hasattr(e, 'message'):
                self.error = e.message
            else:
                self.error = str(e)
            self.connection = None
    
    def close(self):
        self.credentials = None
        self.channel = None
        self.queue_name = None
        self.connection.close()
        self.connection = None 
    
    def send_basic(self, message, queue_name='', args=None):
        self.channel.queue_declare(queue_name, durable=True, arguments=args)
        properties = pika.BasicProperties(expiration=str(Config.RABBITMQ_TTL))
        self.channel.basic_publish(exchange='', routing_key=queue_name, body=message, properties=properties)
    
    def receive_basic(self, queue_name='', args=None):
        self.channel.queue_declare(queue_name, durable=True, arguments=args)
        method_frame, header_frame, body = self.channel.basic_get(queue_name)
        resp = {}
        if method_frame:
            print(" [x] Received %r" % body.decode("utf-8"))
            resp['body'] = body.decode("utf-8")
            self.channel.basic_ack(method_frame.delivery_tag)
        return resp
        
class QueueTool():
    answer = None
    answer_cam_remote = None
    answer_check_in = None
    def __init__(self):
        pass
    def queue_receive_check_in(self):
        if Config.ENABLE_QUEUE:
            consumer = Consumer()
            queue_name = Config.QUEUE_RECEIVE_CHECK
            consumer.receive_basic(QueueTool.callback, queue_name)

    @staticmethod
    def callback(ch, method, properties, body):
        ch.basic_ack(delivery_tag=method.delivery_tag)
        ch.stop_consuming()
        QueueTool.answer = body

    def queue_receive_cam_remote(self):
        if Config.ENABLE_QUEUE:
            queue_name = Config.QUEUE_RECEIVE_CAM
            consumer = Consumer()
            consumer.receive_basic(QueueTool.callback_cam_remote, queue_name, {'x-max-length': 1})

    @staticmethod
    def callback_cam_remote(ch, method, properties, body):
        ch.basic_ack(delivery_tag=method.delivery_tag)
        ch.stop_consuming()
        QueueTool.answer_cam_remote = body

    def queue_send_add_user_info(self, message):
        if Config.ENABLE_QUEUE:
            queue_name = Config.QUEUE_SEND_ADD_USER_INFO
            publisher = Publisher()
            publisher.send_basic(json.dumps(message), queue_name)

    def queue_send_add_user_info_upload(self, message):
        if Config.ENABLE_QUEUE:
            queue_name = Config.QUEUE_SEND_ADD_USER_INFO_UPLOAD
            publisher = Publisher()
            publisher.send_basic(json.dumps(message), queue_name)


    def queue_send_check_in(self, message, ip):
        if Config.ENABLE_QUEUE:
            queue_name = Config.QUEUE_SEND_CHECK_IN
            publisher = Publisher()
            publisher.send_basic(json.dumps(message), queue_name, args={'x-max-length': 1})

    def queue_send_face_128(self, message):
        if Config.ENABLE_QUEUE:
            queue_name = Config.QUEUE_SEND_FACE_128
            publisher = Publisher()
            publisher.send_basic(json.dumps(message), queue_name)
    # @staticmethod
    # def callback_check_in(ch, method, properties, body):
    #     ch.basic_ack(delivery_tag=method.delivery_tag)
    #     ch.stop_consuming()
    #     QueueTool.answer_check_in = body
