import pytemperature
from pyModbusTCP.client import ModbusClient

# Fahrenheit=(Celsius∗1.8)+32
# Celsius = (Fahrenheit - 32)/1.8Celsius=(Fahrenheit−32)/1.8
def FahrenheitToCelsius(fahrenheit = 0):
    celsius = None
    try:
        celsius = pytemperature.f2c(fahrenheit)
    except:
        pass
    return celsius
def CelsiusToFahrenheit(celsius = 0):
    fahrenheit = None
    try:
        fahrenheit = pytemperature.f2c(celsius)
    except:
        pass
    return fahrenheit


from libs.modbus import SwitchConfig, SensorConfig
class oModbusUtils():
    def __init__(self):
        pass
    def getSwitches(self):
        resp = dict(map(lambda x:[x[0],x[1]['name']], SwitchConfig.items()))
        return resp

    def Switch(self, id =0, action='ON'):
        resp = {
            'id': id,
            'name': '',
            'status': None,
            'msg':'',
            'success': False

        }
        if id not in SwitchConfig:
            resp['msg'] = 'id {} not exist'.format(id)
            return resp
        if action not in ['ON', 'OFF', 'STATUS']:
            resp['msg'] = 'Command {} must be ON, OFF, STATUS'.format(action)
            return resp
        SERVER_HOST     = SwitchConfig[id]['SERVER_HOST']
        SERVER_PORT     = SwitchConfig[id]['SERVER_PORT']
        unit_id         = SwitchConfig[id]['unit_id']
        coil            = SwitchConfig[id]['coil']
        resp['name']    = SwitchConfig[id]['name']
        c = ModbusClient(host=SERVER_HOST, port=SERVER_PORT, auto_open=True, auto_close=True, debug= False, unit_id=unit_id)
        try:
            status = c.read_coils(coil)[0]
            if action == 'STATUS':
                resp['status'] = status
                resp['success'] = True
                return resp
            elif action == 'ON':
                if status:
                    resp['status'] = status
                    resp['success'] = True
                    return resp
                c.write_single_coil(coil,1)
                resp['status'] = True
                resp['success'] = True
                return resp
            elif action == 'OFF':
                if status==False:
                    resp['status'] = status
                    resp['success'] = True
                    return resp
                c.write_single_coil(coil,0)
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
        resp = dict(map(lambda x:[x[0],x[1]['name']], SensorConfig.items()))
        return resp
    def Sensor(self, id =0):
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
        try:
            SERVER_HOST     = SensorConfig[id]['SERVER_HOST']
            SERVER_PORT     = SensorConfig[id]['SERVER_PORT']
            unit_id         = SensorConfig[id]['unit_id']
            sub_id          = SensorConfig[id]['id']
            resp['type']    = SensorConfig[id]['type']
            resp['name']    = SensorConfig[id]['name']
            c = ModbusClient(host=SERVER_HOST, port=SERVER_PORT, auto_open=True, auto_close=True, debug= False)
            value = float(c.read_holding_registers(sub_id, 1)[0])
            if SensorConfig[id]['type'] == 'Temperature':
                value = value/100
            if SensorConfig[id]['type'] == 'Humidity':
                value = value/1000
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

