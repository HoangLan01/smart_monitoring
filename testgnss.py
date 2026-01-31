from serial import Serial 
from pynmeagps import NMEAReader
import time
import logging
stream = None
while True:
    logging.info('starting')
    try:
        if stream is not None:
            stream.close()  
    except:
        pass
    try:
        port = "COM3"  
        stream = Serial(port, baudrate = 115200, timeout=3)
        nmr = NMEAReader(stream)
        # Bản tin GPS và GNSS theo tiêu chuẩn NMEA 4.10
        # GBS systemId, signalId
        # GNS navStatus
        # GRS systemId, signalId
        # -> GSA systemId
        # -> GSV signalId
        # RMC navStatus
        for (raw_data, parsed_data) in nmr: 
            if parsed_data.msgID == 'RMC':
                print('-----------------TEST----------------')
                atts = ['EW', 'NS', 'cog', 'date', 'lat', 'lon', 'mv', 'mvEW', 'navStatus', 'posMode', 'spd', 'status', 'time']
                for att in atts:
                    print(att,': ',parsed_data.__dict__[att])
        print('done')
    except Exception as e:
        if hasattr(e, 'message'):
            t_msg = e.message
        else:
            t_msg = str(e)
        logging.error(t_msg)
        print(t_msg)
    
    time.sleep(5)