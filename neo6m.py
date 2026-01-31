import pigpio
from pynmeagps import NMEAReader
import time
import datetime
pi = pigpio.pi()
pi.set_mode(5, pigpio.INPUT)
try:
    pi.bb_serial_read_close(5)
except:
    pass
    print('error on bb_serial_read_close')
try:
    pi.bb_serial_read_open(5, 9600)
except:
    pass
    print('error on bb_serial_read_open')
print('start')
gps_fixed = False
while True:
    try:
        (count, val) = pi.bb_serial_read(5)
        print(count)
        #print(val)
        lines = val.decode().split('\n')
        for line in lines:
            print('         :',line)
            try:
                parsed_data = NMEAReader.parse(line)		
                #print(parsed_data, parsed_data.msgID)
                if parsed_data is not None and parsed_data.msgID == 'RMC' and gps_fixed:
                    params = {}
                    params['error'] = 0
                    params['internal_date'] = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%S.%fZ")
                    #<NMEA(GPRMC, time=04:07:21, status=A, lat=21.0317043333, NS=N, lon=105.769578, EW=E, spd=0.027, cog=, date=2024-05-29, mv=, mvEW=, posMode=D)> RMC
                    atts = ['EW', 'NS', 'cog', 'date', 'lat', 'lon', 'mv', 'mvEW', 'posMode', 'spd', 'status', 'time']
                    for att in atts:
                        if isinstance(parsed_data.__dict__[att], datetime.date): 
                            params[att] = parsed_data.__dict__[att].strftime("%Y%m%dT")
                        elif isinstance(parsed_data.__dict__[att], datetime.time): 
                            params[att] = parsed_data.__dict__[att].strftime("%H%M%S.%fZ")
                        else:
                            params[att] = parsed_data.__dict__[att]
                        # logging.info(att,': ',parsed_data.__dict__[att])
                        # print(att,': ',parsed_data.__dict__[att], type(parsed_data.__dict__[att]))
                    if 'error_msg' in params:
                        del params['error_msg']
                    print('---------')
                    print('GPS NEO6M', params)
                    print('---------')
                if parsed_data is not None and parsed_data.msgID == 'GGA':
#                    GGA          Global Positioning System Fix Data
#                    123519       Fix taken at 12:35:19 UTC
#                    4807.038,N   Latitude 48 deg 07.038' N
#                    01131.000,E  Longitude 11 deg 31.000' E
#                    1            Fix quality: 0 = invalid
#                                           1 = GPS fix (SPS)
#                                           2 = DGPS fix
#                                           3 = PPS fix
#                                           4 = Real Time Kinematic
#                                           5 = Float RTK
#                                           6 = estimated (dead reckoning)
#                                           7 = Manual input mode
#                                           8 = Simulation mode
#                    08           Number of satellites being tracked
#                    0.9          Horizontal dilution of position
#                    545.4,M      Altitude, Meters, above mean sea level
#                    46.9,M       Height of geoid (mean sea level) above WGS84
#                                  ellipsoid
#                    (empty field) time in seconds since last DGPS update
#                    (empty field) DGPS station ID number
#                    *47          the checksum data, always begins with *
                    params = {}
                    atts = ['time', 'lat', 'NS', 'lon', 'EW', 'quality', 'numSV', 'HDOP', 'alt', 'altUnit', 'sep', 'sepUnit', 'diffAge', 'diffStation']
                    for att in atts:
                        if isinstance(parsed_data.__dict__[att], datetime.date): 
                            params[att] = parsed_data.__dict__[att].strftime("%Y%m%dT")
                        elif isinstance(parsed_data.__dict__[att], datetime.time): 
                            params[att] = parsed_data.__dict__[att].strftime("%H%M%S.%fZ")
                        else:
                            params[att] = parsed_data.__dict__[att]
                        # logging.info(att,': ',parsed_data.__dict__[att])
                        # print(att,': ',parsed_data.__dict__[att], type(parsed_data.__dict__[att]))
                    if 'error_msg' in params:
                        del params['error_msg']
                    if int(params['quality'])==0:
                        # pi.set_pull_up_down(2, pigpio.PUD_DOWN)
                        pi.write(2, 0)
                        gps_fixed = False
                        print('---------')
                        print('GPS invalid', params)
                        print('---------')
                    else:
                        # pi.set_pull_up_down(2, pigpio.PUD_UP)
                        pi.write(2, 1)
                        gps_fixed = True
                        print('---------')
                        print('GPS fixed', params)
                        print('---------')
                elif parsed_data is not None:
                    pass
                    #print(parsed_data)
            except Exception as e:
                if hasattr(e, 'message'):
                    t_msg = str(e.message)
                else:
                    t_msg = str(e)
                print('error',t_msg)	
    except:
        pass
        print('error')
    time.sleep(5)
