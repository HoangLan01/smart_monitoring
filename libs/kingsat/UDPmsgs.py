__author__ = 'osb holding jsc'

import socket
import datetime
from geojson import Point
import json

def twos_complement(value, bitWidth):
    if value >= 2**bitWidth:
        # This catches when someone tries to give a value that is out of range
        raise ValueError("Value: {} out of range of {}-bit value.".format(value, bitWidth))
    return value - int((value << 1) & 2**bitWidth)

def encrypt(send_data):
    nk = send_data[5] ^ send_data[4]
    len = send_data[4]
    random = send_data[5]
    for i in range(len):
        if i == 4:
            send_data[i] = len ^ nk
        elif i == 5:
            send_data[i] = ord('c') ^ nk
        else:
            send_data[i] ^= nk
    return send_data

def decrypt(receive_data):
    # print('enrypted msg: ', bytes(bytearray(receive_data)))
    nk = receive_data[5] ^ ord('c')
    len = receive_data[4] ^ nk
    random = nk ^ len
    for i in range(len):
        if i == 4:
            receive_data[i] = len
        elif i == 5:
            receive_data[i] = random
        else:
            receive_data[i] ^= nk
    # print('derypted msg: ', bytes(bytearray(receive_data)))
    return receive_data

def decode(data):
    data = bytes(data)
    resp = {}
    packet_length = None
    # u32  u32_DrvID;         //ACU ID. 32bit
    i_name = 'u32_DrvID'
    i_length  = 4
    _data = []
    for i in range(0, i_length):
        _data.append(data[0])
        data = data[1:]
    # print(i_name, _data)
    _data.reverse()
    i_value = ''.join('{:02x}'.format(x) for x in _data)
    resp[i_name] = str(i_value).upper()
    # u8   u8_lr[2];          //u8_lr[0] is Packet length, u8_lr[1] is random number
    i_name = 'packet_length'
    i_length  = 4
    _data = []
    for i in range(0, i_length):
        _data.append(data[0])
        data = data[1:]
    # print(i_name, _data)
    i_value = int(_data[0])
    resp[i_name] = i_value
    packet_length = i_value
    # u32  u32_UTCtimestamp;  //32-bit UTC timestamp
    i_name = 'u32_UTCtimestamp'
    i_length  = 4
    _data = []
    for i in range(0, i_length):
        _data.append(data[0])
        data = data[1:]
    _data.reverse()
    i_value = int.from_bytes(bytes(bytearray(_data)), byteorder='big')
    # print(i_name, _data)
    resp[i_name] = i_value
    resp['UTCtime'] = datetime.datetime.fromtimestamp(i_value).strftime("%Y%m%dT%H%M%S.%fZ")

    # Antenna longitude & Latitude
    lon = None
    lat = None
    if packet_length == 68:
        # s16  s16_GPSlngx100;    //Antenna longitude. For example：11353 ==> 113.53E  -11353 ==> 113.53W
        i_name = 's16_GPSlngx100'
        i_length  = 2
        _data = []
        for i in range(0, i_length):
            _data.append(data[0])
            data = data[1:]
        _data.reverse()
        i_value = int.from_bytes(bytes(bytearray(_data)), byteorder='big')
        resp[i_name] = i_value
        lon = float(i_value/100)

        # s16  s16_GPSlatx100;    //Antenna Latitude.  For example：2273  ==> 22.73N   -2273  ==> 22.73S
        i_name = 's16_GPSlatx100'
        i_length  = 2
        _data = []
        for i in range(0, i_length):
            _data.append(data[0])
            data = data[1:]
        _data.reverse()
        i_value = int.from_bytes(bytes(bytearray(_data)), byteorder='big')
        resp[i_name] = i_value
        lat = float(i_value/100)
    elif packet_length == 72:
        # s16  s16_GPSlngx100;    //Antenna longitude. For example：11353 ==> 113.53E  -11353 ==> 113.53W
        i_name = 's16_GPSlngx1000000'
        i_length  = 4
        _data = []
        for i in range(0, i_length):
            _data.append(data[0])
            data = data[1:]
        _data.reverse()

        i_value = twos_complement(int.from_bytes(bytes(bytearray(_data)), byteorder='big'),8*i_length)
        resp[i_name] = i_value
        lon = float(i_value/1000000)
        # s16  s16_GPSlatx100;    //Antenna Latitude.  For example：2273  ==> 22.73N   -2273  ==> 22.73S
        i_name = 's16_GPSlatx1000000'
        i_length  = 4
        _data = []
        for i in range(0, i_length):
            _data.append(data[0])
            data = data[1:]
        _data.reverse()
        i_value = twos_complement(int.from_bytes(bytes(bytearray(_data)), byteorder='big'),8*i_length)
        resp[i_name] = i_value
        lat = float(i_value/1000000)
    else:
        return {}
    if lat is not None and lon is not None:
        resp['location'] = { 'type': "Point", 'coordinates': Point((float(lon), float(lat)))['coordinates'] }
        resp['lon'] = lon
        resp['lat'] = lat

    # u16  u16_AGC;           // VSAT-agc
    i_name = 'u16_AGC'
    i_length  = 2
    _data = []
    for i in range(0, i_length):
        _data.append(data[0])
        data = data[1:]
    _data.reverse()
    i_value = int.from_bytes(bytes(bytearray(_data)), byteorder='big')
    resp[i_name] = i_value
    # u8   u8_SNRx10;         // VSAT-SNR	SNRx10  89 => 8.9
    i_name = 'u8_SNRx10'
    i_length  = 2
    _data = []
    for i in range(0, i_length):
        _data.append(data[0])
        data = data[1:]
    # print(i_name, _data)
    i_value = int(_data[0])
    # i_value = int.from_bytes(bytes(bytearray(_data[0])), byteorder='big')
    resp[i_name] = i_value
    # u16  u16_AZx100;    	// Antenna  AZx100  18962 => 189.62
    i_name = 'u16_AZx100'
    i_length  = 2
    _data = []
    for i in range(0, i_length):
        _data.append(data[0])
        data = data[1:]
    _data.reverse()
    i_value = int.from_bytes(bytes(bytearray(_data)), byteorder='big')
    resp[i_name] = i_value
    # s16  s16_ELx100;        // Antenna  ELx100  4923 => 49.23
    i_name = 's16_ELx100'
    i_length  = 2
    _data = []
    for i in range(0, i_length):
        _data.append(data[0])
        data = data[1:]
    _data.reverse()
    i_value = int.from_bytes(bytes(bytearray(_data)), byteorder='big')
    resp[i_name] = i_value
    # u8   u8_Antstatus;      /* Antenna state ,
    i_name = 'u8_Antstatus'
    i_length  = 2
    _data = []
    for i in range(0, i_length):
        _data.append(data[0])
        data = data[1:]
    i_value = int(_data[0])
    resp[i_name] = i_value
    u8_Antstatus = {
        0:'Init',
        1:'Search',
        2:'Tracking',
        3:'Error',
        4:'Sleep',
        5:'Loss',
        7:'Switch'
    }
    if i_value in u8_Antstatus:
        resp[i_name+'_description'] = u8_Antstatus[i_value]

    # s16  s16_Satlngx10;     //Track the longitude of the satellite. valuex10  For example：875 ==> 87.5E  -875 ==>87.5W
    i_name = 's16_Satlngx10'
    i_length  = 2
    _data = []
    for i in range(0, i_length):
        _data.append(data[0])
        data = data[1:]
    _data.reverse()
    i_value = int.from_bytes(bytes(bytearray(_data)), byteorder='big')
    resp[i_name] = i_value
    # u32  s32_modemsn;       //MODEM SN  For example：012345
    i_name = 's32_modemsn'
    i_length  = 4
    _data = []
    for i in range(0, i_length):
        _data.append(data[0])
        data = data[1:]
    # print(i_name, _data)
    _data.reverse()
    i_value = int.from_bytes(bytes(bytearray(_data)), byteorder='big')
    resp[i_name] = i_value
    
    # u8   u8_gpsnumber;		//
    i_name = 'u8_gpsnumber'
    i_length  = 1
    _data = []
    for i in range(0, i_length):
        _data.append(data[0])
        data = data[1:]
    i_value = int.from_bytes(bytes(bytearray(_data)), byteorder='big')
    resp[i_name] = i_value


    # u8   u8_aduver[7];      //Software version of the antenna.  V1.1.01  
    i_name = 'u8_aduver'
    i_length  = 7
    _data = []
    for i in range(0, i_length):
        _data.append(data[0])
        data = data[1:]
    i_value = bytes(bytearray(_data)).decode('utf-8')
    resp[i_name] = i_value

    # u8   u8_bduver[6];      //Software version of the acu.    V1.1.1  
    i_name = 'u8_bduver'
    i_length  = 6
    _data = []
    for i in range(0, i_length):
        _data.append(data[0])
        data = data[1:]
    i_value = bytes(bytearray(_data)).decode('utf-8')
    resp[i_name] = i_value

    # u8   u8_errcode[3];     // char*[]==>E01  u8_errcode[0]='E';u8_errcode[1]=0;u8_errcode[2]=1;
    i_name = 'u8_errcode'
    i_length  = 4
    _data = []
    for i in range(0, i_length):
        _data.append(data[0])
        data = data[1:]
    _data.reverse()
    _data.pop(0)
    # print(i_name, _data)
    # i_value = bytes(bytearray(_data)).decode('utf-8')
    try:
        if int(bytes.fromhex(f'{_data[0]:02d}' )[0]) > ord('A'):
            i_value = chr(int(bytes.fromhex(f'{_data[0]:02d}' )[0])) 
        else:
            i_value =str(int(bytes.fromhex(f'{_data[0]:02d}' )[0])) 

        if int(bytes.fromhex(f'{_data[1]:02d}' )[0]) > ord('A'):
            i_value += chr(int(bytes.fromhex(f'{_data[1]:02d}' )[0])) 
        else:
            i_value +=str(int(bytes.fromhex(f'{_data[1]:02d}' )[0])) 

        if int(bytes.fromhex(f'{_data[2]:02d}' )[0]) > ord('A'):
            i_value += chr(int(bytes.fromhex(f'{_data[2]:02d}' )[0])) 
        else:
            i_value +=str(int(bytes.fromhex(f'{_data[2]:02d}' )[0])) 

    except:
        i_value = bytes(bytearray(_data[0])).decode('utf-8')+str(int.from_bytes(bytes(bytearray(_data[1])), byteorder='big'))+str(int.from_bytes(bytes(bytearray(_data[2])), byteorder='big'))
    resp[i_name] = i_value
    # 						// normal condition ==>CER  u8_errcode[0]='C';u8_errcode[1]='E';u8_errcode[2]='R';
    # u16  u16_IFfreq;        //IF frequency IFx10  17392==>1739.2MHz
    i_name = 'u16_IFfreq'
    i_length  = 2
    _data = []
    for i in range(0, i_length):
        _data.append(data[0])
        data = data[1:]
    _data.reverse()
    i_value = int.from_bytes(bytes(bytearray(_data)), byteorder='big')
    resp[i_name] = i_value
    # u16  u16_lnblo;		    //Local frequency of LNB  10600
    i_name = 'u16_lnblo'
    i_length  = 2
    _data = []
    for i in range(0, i_length):
        _data.append(data[0])
        data = data[1:]
    _data.reverse()
    i_value = int.from_bytes(bytes(bytearray(_data)), byteorder='big')
    resp[i_name] = i_value
    # u8   polar;             //polarization	0:V  1:H
    i_name = 'polar'
    i_length  = 2
    _data = []
    for i in range(0, i_length):
        _data.append(data[0])
        data = data[1:]
    # print(i_name, _data)
    _data.reverse()
    _data.pop(0)
    # i_value = int.from_bytes(bytes(bytearray(_data)), byteorder='big')
    i_value = chr(int(_data[0]))
    resp[i_name] = i_value
    # u16  Symb;         	    //symbol rate 45000KHz
    i_name = 'Symb'
    i_length  = 2
    _data = []
    for i in range(0, i_length):
        _data.append(data[0])
        data = data[1:]
    _data.reverse()
    i_value = int.from_bytes(bytes(bytearray(_data)), byteorder='big')
    resp[i_name] = i_value
    # s8   Skewoffset;		//Skewoffset of antenna polarization  +90~-90
    i_name = 'Skewoffset'
    i_length  = 2
    _data = []
    for i in range(0, i_length):
        _data.append(data[0])
        data = data[1:]
    _data.reverse()
    _data.pop(0)
    i_value = int.from_bytes(bytes(bytearray(_data)), byteorder='big')
    resp[i_name] = i_value
    # u16  bduvolx10;			//BDU voltage	477 ==> 47.7V
    i_name = 'bduvolx10'
    i_length  = 2
    _data = []
    for i in range(0, i_length):
        _data.append(data[0])
        data = data[1:]
    _data.reverse()
    i_value = int.from_bytes(bytes(bytearray(_data)), byteorder='big')
    resp[i_name] = i_value
    # u8   aduvolx10;			//ADU voltage	236 ==> 23.6V
    i_name = 'aduvolx10'
    i_length  = 2
    _data = []
    for i in range(0, i_length):
        _data.append(data[0])
        data = data[1:]
    _data.reverse()
    _data.pop(0)
    i_value = int.from_bytes(bytes(bytearray(_data)), byteorder='big')
    resp[i_name] = i_value
    # u16  powerx10;			//Antenna power 926 ==> 92.6W
    i_name = 'powerx10'
    i_length  = 2
    _data = []
    for i in range(0, i_length):
        _data.append(data[0])
        data = data[1:]
    _data.reverse()
    i_value = int.from_bytes(bytes(bytearray(_data)), byteorder='big')
    resp[i_name] = i_value
    # u8   crc;               //Data checksum crc
    i_name = 'crc'
    i_length  = 1
    _data = []
    for i in range(0, i_length):
        _data.append(data[0])
        data = data[1:]
    _data.reverse()
    i_value = int.from_bytes(bytes(bytearray(_data)), byteorder='big')
    resp[i_name] = i_value
    return resp


class InformationReturnSystem:
    def __init__(self):
        b'W4\x99dD\x9e\x00\x00\xa9\x85\rb*)&\x08K\x83\x00\x00Oje\x11\x01\x00\xd1\x02\x00\x00\x00\x00\x00V3.1.01V4.7.4\x00\x00\x00\x00\x1aIh)H\x00\xbc\x07\x00\x00\xe5\x01\xea\x00\xf2\x01\x00\xe3'
        # u32  u32_DrvID;         //ACU ID. 32bit
        self.u32_DrvID = 0
        # u8   u8_lr[2];          //u8_lr[0] is Packet length, u8_lr[1] is random number
        self.u8_lr = [0, 0]
        # u32  u32_UTCtimestamp;  //32-bit UTC timestamp
        self.u32_UTCtimestamp = 0
        # s16  s16_GPSlngx100;    //Antenna longitude. For example：11353 ==> 113.53E  -11353 ==> 113.53W
        self.s16_GPSlngx100 = 0
        # s16  s16_GPSlatx100;    //Antenna Latitude.  For example：2273  ==> 22.73N   -2273  ==> 22.73S
        self.s16_GPSlatx100 = 0
        # u16  u16_AGC;           // VSAT-agc
        self.u16_AGC = 0
        # u8   u8_SNRx10;         // VSAT-SNR	SNRx10  89 => 8.9
        self.u8_SNRx10 = 0
        # u16  u16_AZx100;    	// Antenna  AZx100  18962 => 189.62
        self.u16_AZx100 = 0
        # s16  s16_ELx100;        // Antenna  ELx100  4923 => 49.23
        self.s16_ELx100 = 0
        # u8   u8_Antstatus;      /* Antenna state ,
        # 						   u8_Antstatus =
        # 									0:Init;
        # 									1:Search;
        # 									2:Tracking;
        # 									3:Error;
        # 									4:Sleep;
        # 									5:Loss;
        # 									7:Switch;
        # 						*/				
        self.u8_Antstatus = 0
        # s16  s16_Satlngx10;     //Track the longitude of the satellite. valuex10  For example：875 ==> 87.5E  -875 ==>87.5W
        self.s16_Satlngx10 = 0
        # u32  s32_modemsn;       //MODEM SN  For example：012345
        self.s32_modemsn = 0
        # u8   u8_gpsnumber;		//
        self.u8_gpsnumber = 0
        # u8   u8_aduver[7];      //Software version of the antenna.  V1.1.01  
        self.u8_aduver = 0
        # u8   u8_bduver[6];      //Software version of the acu.    V1.1.1  
        self.u8_bduver = 0
        # u8   u8_errcode[3];     // char*[]==>E01  u8_errcode[0]='E';u8_errcode[1]=0;u8_errcode[2]=1;
        self.u8_errcode = 0
        # 						// normal condition ==>CER  u8_errcode[0]='C';u8_errcode[1]='E';u8_errcode[2]='R';
        # u16  u16_IFfreq;        //IF frequency IFx10  17392==>1739.2MHz
        self.u16_IFfreq = 0
        # u16  u16_lnblo;		    //Local frequency of LNB  10600
        self.u16_lnblo = 0
        # u8   polar;             //polarization	0:V  1:H
        self.polar = 0
        # u16  Symb;         	    //symbol rate 45000KHz
        self.Symb = 0
        # s8   Skewoffset;		//Skewoffset of antenna polarization  +90~-90
        self.Skewoffset = 0
        # u16  bduvolx10;			//BDU voltage	477 ==> 47.7V
        self.bduvolx10 = 0
        # u8   aduvolx10;			//ADU voltage	236 ==> 23.6V
        self.aduvolx10 = 0
        # u16  powerx10;			//Antenna power 926 ==> 92.6W
        self.powerx10 = 0
        # u8   crc;               //Data checksum crc
        self.crc = 0
def oneRecord(data):
    resp = {}
    resp['enrypted'] = str(data)
    data = bytes(bytearray(decrypt(list(data))))
    resp['derypted'] = str(data)
    resp['decode'] = decode(data)
    return resp
