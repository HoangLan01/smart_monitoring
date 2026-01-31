import pika
from libs.queueUtils.config_queue import Config

class Publisher(object):
    def __init__(self):
        self.credentials = pika.PlainCredentials(Config.RABBITMQ_USERNAME, Config.RABBITMQ_PASSWORD)
        self.parameters = pika.ConnectionParameters(host=Config.RABBITMQ_HOST, port=Config.RABBITMQ_PORT, credentials=self.credentials)

    def init(self):
        self.connection = pika.BlockingConnection(parameters=self.parameters)
        self.channel = self.connection.channel()

    def send_basic(self, message, queue_name, args=None):
        self.init()
        self.channel.queue_declare(queue_name, durable=True, arguments=args)
        self.channel.basic_publish(exchange='', routing_key=queue_name, body=message)
        self.connection.close()

    def send_fanout(self, exchange_name, message):
        self.init()
        self.exchange = self.channel.exchange_declare(exchange=exchange_name, exchange_type='fanout')
        self.channel.basic_publish(exchange=exchange_name, routing_key='', body=message)
        self.connection.close()

    def send_topic(self, exchange_name, message, routing_key):
        self.init()
        self.exchange = self.channel.exchange_declare(exchange=exchange_name, exchange_type='topic')
        self.channel.basic_publish(exchange=exchange_name, routing_key=routing_key, body=message)
        self.connection.close()

    def send_direct_advance(self, exchange_name, message, routing_key):
        self.init()
        self.exchange = self.channel.exchange_declare(exchange=exchange_name, exchange_type='direct')
        self.channel.basic_publish(exchange=exchange_name, routing_key=routing_key, body=message)
        self.connection.close()


class Consumer(object):

    def __init__(self):
        self.credentials = pika.PlainCredentials(Config.RABBITMQ_USERNAME, Config.RABBITMQ_PASSWORD)
        self.parameters = pika.ConnectionParameters(host=Config.RABBITMQ_HOST, port=Config.RABBITMQ_PORT, credentials=self.credentials)

    def init(self):
        self.connection = pika.BlockingConnection(parameters=self.parameters)
        self.channel = self.connection.channel()
    def receive_basic_all(self, callback, queue_name='', args=None):
        self.init()
        res = self.channel.queue_declare(queue_name, durable=True, arguments=args)
        self.channel.basic_consume(queue=queue_name, on_message_callback=callback)
        # try:
        self.channel.start_consuming()
        # except:
            # self.connection.close()

    def receive_basic(self, callback, queue_name='', args=None):
        self.init()
        res = self.channel.queue_declare(queue_name, durable=True, arguments=args)
        message_count = res.method.message_count
        self.channel.basic_qos(prefetch_count=1)
        self.channel.basic_consume(queue=queue_name, on_message_callback=callback)
        if message_count > 0:
            try:
                self.channel.start_consuming()
            except Exception:
                print(Exception)
                self.connection.close()
        else:
            self.connection.close()

    def receive_fanout(self, exchange_name, callback):
        self.init()
        self.channel.exchange_declare(exchange=exchange_name, exchange_type='fanout')
        rs = self.channel.queue_declare(queue='')
        queue_name = rs.method.queue
        self.channel.queue_bind(exchange=exchange_name, queue=queue_name)
        self.channel.basic_consume(queue=queue_name, on_message_callback=callback)
        try:
            self.channel.start_consuming()
        except:
            self.connection.close()

    def receive_topic(self, exchange_name, callback, binding_keys=list([])):
        self.init()
        self.channel.exchange_declare(exchange=exchange_name, exchange_type='topic')
        rs = self.channel.queue_declare(queue='')
        queue_name = rs.method.queue
        for binding_key in binding_keys:
            self.channel.queue_bind(exchange=exchange_name, queue=queue_name, routing_key=binding_key)
        self.channel.basic_consume(queue=queue_name, on_message_callback=callback)
        try:
            self.channel.start_consuming()
        except:
            self.connection.close()

    def receive_direct_advance(self, exchange_name, callback, binding_keys=list([])):
        self.init()
        self.channel.exchange_declare(exchange=exchange_name, exchange_type='direct')
        rs = self.channel.queue_declare(queue='')
        queue_name = rs.method.queue
        for binding_key in binding_keys:
            self.channel.queue_bind(exchange=exchange_name, queue=queue_name, routing_key=binding_key)
        self.channel.basic_consume(queue=queue_name, on_message_callback=callback)
        try:
            self.channel.start_consuming()
        except:
            self.connection.close()