from pymodbus.client import ModbusSerialClient as ModbusClient
client= ModbusClient(method = "rtu", port="COM5", baudrate = 9600)
client.connect()
print(client.read_holding_registers(slave=0x02, address=0x00).registers)
print(client.read_holding_registers(slave=0x02, address=0x01).registers)
print(client.read_holding_registers(slave=0x02, address=0x02).registers)
print(client.read_holding_registers(slave=0x02, address=0x03).registers)
print(client.read_holding_registers(slave=0x02, address=0x04).registers)
print(client.read_holding_registers(slave=0x02, address=0x05).registers)
client.send(address, value)
client.close()

from pymodbus.client import ModbusTcpClient as ModbusClient
from pymodbus.transaction import ModbusRtuFramer
client = ModbusClient(host='192.168.11.111', port=8899, framer=ModbusRtuFramer)
client.connect()
# on off công tắc
client.write_coil(0,1, slave=0x04)
client.write_coil(address= 0,value= 0, slave=0x04)
print(client.read_discrete_inputs(slave=0x04, address=0xcc)) 
client.read_coils(address = 1, count=8, slave=0x04)
# nhiệt độ, độ ẩm, ánh sáng
print(client.read_holding_registers(slave=0x05, address=0x01).registers)
print(client.read_holding_registers(slave=0x05, address=0x02).registers)
print(client.read_holding_registers(slave=0x05, address=0x03).registers)
client.read_discrete_inputs(slave=0x04, address=0x00, count=8).bits
x = client.read_discrete_inputs(slave=0x01, count=4, address=1) 
x.bits

client.close()