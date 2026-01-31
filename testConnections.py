import sys
from sqlalchemy import create_engine
from config import Config
from sqlalchemy.exc import OperationalError
import pika
from pika.exchange_type import ExchangeType
from libs.queueUtils.config_queue import Config as rbConfig


def check_db_connection(sqlalchemy_database_uri):
    """
    :param sqlalchemy_database_uri:
    :return: 
    """
    base_error_message = f'There was a problem connecting to the database {sqlalchemy_database_uri}. Please check your config.ini file.'
    try:
        engine = create_engine(sqlalchemy_database_uri)
        engine.connect()
        print("connect to database {} successfull".format(sqlalchemy_database_uri))
    except ValueError:
        raise Exception(base_error_message)
    except OperationalError:
        raise Exception(base_error_message)

# [RABBITMQ]
# Host = 10.10.12.12
# Port = 5672
# API_PORT = 15672
# Username = guest
# Password = guest
# CORE_QUEUE = core
RABBITMQ_USERNAME = rbConfig.RABBITMQ_USERNAME
RABBITMQ_PASSWORD = rbConfig.RABBITMQ_PASSWORD
RABBITMQ_HOST = rbConfig.RABBITMQ_HOST
RABBITMQ_PORT = rbConfig.RABBITMQ_PORT

def callback(ch, method, properties, body):
    print(" [x] %r:%r" % (method.routing_key, body.decode("utf-8")))

def check_rabbitmq_connection():
    base_error_message = f'There was a problem connecting to the RABBITMQ {RABBITMQ_HOST}:{RABBITMQ_PORT} {RABBITMQ_USERNAME}/{RABBITMQ_PASSWORD}. Please check your config.ini file.'
    try:
        credentials = pika.PlainCredentials(RABBITMQ_USERNAME, RABBITMQ_PASSWORD)
        parameters = pika.ConnectionParameters(host=RABBITMQ_HOST, port=RABBITMQ_PORT, credentials=credentials)
        connection = pika.BlockingConnection(parameters)
        # test channel hello
        channel = connection.channel()
        channel.queue_declare(queue='hello')
        routing_key = 'hello'
        channel.basic_publish(exchange='',routing_key=routing_key,body='Hello World!',properties=pika.BasicProperties(expiration='60000'))
        print(" [x] Sent 'Hello World!'")
        isGo = True
        iCount = 0
        while isGo:
            method_frame, header_frame, body = channel.basic_get(routing_key)
            if method_frame:
                iCount+=1
                print(" [x] Received %r" % body.decode("utf-8"))
                channel.basic_ack(method_frame.delivery_tag)
            else:
                isGo = False
                if iCount==0:
                    print('No message returned')
        channel.queue_delete(queue='hello')
        connection.close()
        print("connect to RABBITMQ {}:{} successfull".format(RABBITMQ_HOST,RABBITMQ_PORT))
    except pika.exceptions.AMQPConnectionError:
        print("pika.exceptions.AMQPConnectionError")
        raise Exception(base_error_message)
    except pika.exceptions.ChannelClosedByBroker:
        print("pika.exceptions.ChannelClosedByBroker")
        raise Exception(base_error_message)
    except Exception as err:
        print(f"Unexpected {err=}, {type(err)=}")
        raise Exception(base_error_message)

EXCHANGE = 'message'
EXCHANGE_TYPE = ExchangeType.direct
QUEUE = 'text'
ROUTING_KEY = 'example.text'

def consuming_rabbitmq_msg():
    credentials = pika.PlainCredentials(RABBITMQ_USERNAME, RABBITMQ_PASSWORD)
    parameters = pika.ConnectionParameters(host=RABBITMQ_HOST, port=RABBITMQ_PORT, credentials=credentials)
    connection = pika.BlockingConnection(parameters)
    channel1 = connection.channel()
    channel1.exchange_declare(exchange=EXCHANGE, exchange_type=EXCHANGE_TYPE)
    channel2 = connection.channel()
    result = channel2.queue_declare(queue='', exclusive=True)
    queue_name = result.method.queue
    channel2.queue_bind(exchange=EXCHANGE, queue=queue_name, routing_key=ROUTING_KEY)
    print(' [*] Waiting for logs. To exit press CTRL+C')
    channel2.basic_consume(queue=queue_name, on_message_callback=callback, auto_ack=True)
    channel2.start_consuming()
    connection.close()

def send_rabbitmq_msg():
    try:
        credentials = pika.PlainCredentials(RABBITMQ_USERNAME, RABBITMQ_PASSWORD)
        parameters = pika.ConnectionParameters(host=RABBITMQ_HOST, port=RABBITMQ_PORT, credentials=credentials)
        connection = pika.BlockingConnection(parameters)
        channel1 = connection.channel()
        channel1.confirm_delivery()
        channel1.exchange_declare(exchange=EXCHANGE, exchange_type=EXCHANGE_TYPE)
        channel1.basic_publish(exchange=EXCHANGE, routing_key=ROUTING_KEY, body='Hello World!', mandatory=True)
        print(" [x] Sent %r:%r" % (ROUTING_KEY, 'Hello World!'))
        connection.close()
        return True
    except pika.exceptions.UnroutableError:
        print ("pika.exceptions.UnroutableError")
        return False
    except Exception as err:
        raise Exception()

if __name__ == '__main__':
    if len(sys.argv) == 1:
        DB_URL = Config.SQLALCHEMY_DATABASE_URI
        print('--------------------------------------------')
        print('      Testing connection to database')
        print('--------------------------------------------')
        check_db_connection(DB_URL)
        print('--------------------------------------------')
        print('      Testing connection to RabbitMQ')
        print('--------------------------------------------')
        check_rabbitmq_connection()
        print('--------------------------------------------')
        print ('\n'.join([
            'For more test RabbitMQ send and receiver',
            'Please try',
            'python check_connections.py 1',
            'python check_connections.py 2',
            'in difference terminal windows'
            ]))
        print('--------------------------------------------')
    elif len(sys.argv) ==2:
        type = sys.argv[1] 
        if type == '1':
            print ('RabbitMQ consuming')
            consuming_rabbitmq_msg()
        elif type == '2':
            print ('RabbitMQ sending Hello world')
            send_rabbitmq_msg()
        else:
            print(sys.argv[1], ' - parameter must 1 or 2')
        # 
