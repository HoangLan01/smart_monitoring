import time
import json
import threading
from pymodbus.client import ModbusTcpClient as ModbusClient
from pymodbus.transaction import ModbusRtuFramer

ModbusConfig = {}
SwitchConfig = {}
SensorConfig = {}
DiscreteConfig = {}
ModbusHubs = {}
try:
    f = open('libs/modbus/config.json')
    _config = json.load(f)
    ModbusConfig = _config
    if 'Switchs' in _config:
        _configSwitchs =  _config['Switchs']
        for item in _configSwitchs:
            if item['SERVER_HOST'] not in ModbusHubs.keys():
                ModbusHubs[item['SERVER_HOST']] = {
                    "SERVER_HOST": item['SERVER_HOST'],
                    "SERVER_PORT": item['SERVER_PORT'],
                    'client': None
                }
            SwitchConfig[item['ID']] = item
            pass
    if 'Sensors' in _config:
        _configSensors =  _config['Sensors']
        for item in _configSensors:
            if item['SERVER_HOST'] not in ModbusHubs.keys():
                ModbusHubs[item['SERVER_HOST']] = {
                    "SERVER_HOST": item['SERVER_HOST'],
                    "SERVER_PORT": item['SERVER_PORT'],
                    'client': None
                }
            SensorConfig[item['ID']] = item
    if 'Discretes' in _config:
        _discreteConfig =  _config['Discretes']
        for item in _discreteConfig:
            if item['SERVER_HOST'] not in ModbusHubs.keys():
                ModbusHubs[item['SERVER_HOST']] = {
                    "SERVER_HOST": item['SERVER_HOST'],
                    "SERVER_PORT": item['SERVER_PORT'],
                    'client': None
                }
            DiscreteConfig[item['ID']] = item
except:
    pass

def ModbusSetup():
    global ModbusHubs
    for key, item in ModbusHubs.items():
        client = ModbusClient(host=item['SERVER_HOST'], port=item['SERVER_PORT'], framer=ModbusRtuFramer)
        _lock = threading.Lock()
        with _lock:
            if client.connect():
                ModbusHubs[item['SERVER_HOST']]['client'] = client
        pass
    pass

class ModbusHub:
    ModbusSetup()
    global SwitchConfig, SensorConfig, DiscreteConfig, ModbusHubs
    def __init__(self):
        self.SwitchConfig = SwitchConfig
        self.SensorConfig = SensorConfig
        self.DiscreteConfig = DiscreteConfig
        self.ModbusHubs = ModbusHubs

        pass
    def getSwitches(self):
        resp = dict(map(lambda x:[x[0],x[1]['name']], self.SwitchConfig.items()))
        return resp
    
    def connect(self, client):
        _lock = threading.Lock()
        with _lock:
            try:
                return client.connect()
            except:
                return False
    
    def Switch(self, id =0, action='ON'):
        resp = {
            'id': id,
            'name': '',
            'status': None,
            'msg':'',
            'success': False

        }
        client = ModbusHubs[self.SwitchConfig[id]['SERVER_HOST']]['client']
        if id not in self.SwitchConfig:
            resp['msg'] = 'id {} not exist'.format(id)
            return resp
        if action not in ['ON', 'OFF', 'STATUS']:
            resp['msg'] = 'Command {} must be ON, OFF, STATUS'.format(action)
            return resp
        if client is None:
            resp['msg'] = 'Modbus HUB {} is Error'.format(SwitchConfig[id]['SERVER_HOST'])
            return resp
        if self.connect(client)!=True:
            resp['msg'] = 'Modbus HUB {} is Error'.format(SwitchConfig[id]['SERVER_HOST'])
            return resp
        SERVER_HOST     = SwitchConfig[id]['SERVER_HOST']
        SERVER_PORT     = SwitchConfig[id]['SERVER_PORT']
        slave           = self.SwitchConfig[id]['slave']
        address         = self.SwitchConfig[id]['address']
        count           = self.SwitchConfig[id]['count']
        resp['name']    = self.SwitchConfig[id]['name']
        try:
            status = client.read_coils(address = address, count=count, slave=slave).bits[0]
            if action == 'STATUS':
                resp['status'] = status
                resp['success'] = True
                return resp
            elif action == 'ON':
                if status:
                    resp['status'] = status
                    resp['success'] = True
                    return resp
                client.write_coil(address= address,value= 1, slave=slave)
                resp['status'] = True
                resp['success'] = True
                return resp
            elif action == 'OFF':
                if status==False:
                    resp['status'] = status
                    resp['success'] = True
                    return resp
                client.write_coil(address= address,value= 0, slave=slave)
                resp['status'] = False
                resp['success'] = True
                return resp
        except Exception as e:
            if hasattr(e, 'message'):
                resp['msg'] = e.message
            else:
                resp['msg'] = str(e)
            resp['success'] = False
            return resp

        pass
    def getSensors(self):
        resp = dict(map(lambda x:[x[0],x[1]['name']], self.SensorConfig.items()))
        return resp
    
    def Sensor(self, id =0):
        SensorConfig = self.SensorConfig
        resp = {
            'id': id,
            'type': '',
            'name': '',
            'value': 0,
            'msg':'',
            'success': False
        }
        if id not in SensorConfig:
            resp['msg'] = 'id {} not exist'.format(id)
            resp['success'] = False
            return resp
        client = ModbusHubs[self.SensorConfig[id]['SERVER_HOST']]['client']
        if client is None:
            resp['msg'] = 'Modbus HUB {} is Error'.format(SensorConfig[id]['SERVER_HOST'])
            return resp
        if self.connect(client)!=True:
            resp['msg'] = 'Modbus HUB {} is Error'.format(SensorConfig[id]['SERVER_HOST'])
            return resp
        try:
            SERVER_HOST     = SensorConfig[id]['SERVER_HOST']
            SERVER_PORT     = SensorConfig[id]['SERVER_PORT']
            slave           = SensorConfig[id]['slave']
            address         = SensorConfig[id]['address']
            count           = SensorConfig[id]['count']
            resp['type']    = SensorConfig[id]['type']
            resp['name']    = SensorConfig[id]['name']
            value = float(client.read_holding_registers(slave=slave, address=address,count=count).registers[0])
            if SensorConfig[id]['type'] == 'Temperature':
                value = value/10
            if SensorConfig[id]['type'] == 'Humidity':
                value = value/10
            resp['value'] = value
            resp['success'] = True
            return resp
        except Exception as e:
            if hasattr(e, 'message'):
                resp['msg'] = e.message
            else:
                resp['msg'] = str(e)
            resp['success'] = False
            return resp

    def getDiscreates(self):
        resp = dict(map(lambda x:[x[0],x[1]['name']], self.DiscreteConfig.items()))
        return resp
    
    def Discreate(self, id =0):
        DiscreteConfig = self.DiscreteConfig
        resp = {
            'id': id,
            'type': '',
            'name': '',
            'value': 0,
            'msg':'',
            'success': False
        }
        if id not in DiscreteConfig:
            resp['msg'] = 'id {} not exist'.format(id)
            resp['success'] = False
            return resp
        client = ModbusHubs[self.DiscreteConfig[id]['SERVER_HOST']]['client']
        if client is None:
            resp['msg'] = 'Modbus HUB {} is Error'.format(DiscreteConfig[id]['SERVER_HOST'])
            return resp
        if self.connect(client)!=True:
            resp['msg'] = 'Modbus HUB {} is Error'.format(DiscreteConfig[id]['SERVER_HOST'])
            return resp
        try:
            SERVER_HOST     = DiscreteConfig[id]['SERVER_HOST']
            SERVER_PORT     = DiscreteConfig[id]['SERVER_PORT']
            slave           = DiscreteConfig[id]['slave']
            address         = DiscreteConfig[id]['address']
            count           = DiscreteConfig[id]['count']
            resp['type']    = DiscreteConfig[id]['type']
            resp['name']    = DiscreteConfig[id]['name']
            value = client.read_discrete_inputs(slave=slave, count=count, address=address).bits[0]
            resp['value'] = value
            resp['success'] = True
            return resp
        except Exception as e:
            if hasattr(e, 'message'):
                resp['msg'] = e.message
            else:
                resp['msg'] = str(e)
            resp['success'] = False
            return resp
    

