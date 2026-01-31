__author__ = 'osb holding jsc'
from ast import Return
from datetime import datetime
from decimal import Decimal
import dateutil
import json

import math, numpy


import re
import functools
from io import BytesIO, StringIO
from werkzeug.datastructures import FileStorage

def floatHourToTime(fh):
    hours, hourSeconds = divmod(fh, 1)
    minutes, seconds = divmod(hourSeconds * 60, 1)
    return (
        int(hours),
        int(minutes),
        int(seconds * 60),
    )

def excel_to_time(excel_date = 42139.23213):
    excel_date = float(excel_date)
    dt = datetime.fromordinal(datetime(1900, 1, 1).toordinal() + int(excel_date) - 2)
    hour, minute, second = floatHourToTime(excel_date % 1)
    dt = dt.replace(hour=hour, minute=minute, second=second)
    return dt

def valid_latlg(lat=0.0, lon=0.0, latlg = ''):
    try:
        if len(latlg)>0:
            lat = float(latlg.split(',')[0])
            lon = float(latlg.split(',')[1])
        if lon < -180 or lon> 180:
            return False
        if lat < -90 or lat > 90:
            return False
        if lat==0 and lon ==0:
            return False
        return True
    except:
        return False

def name_to_unique(_name = ''):
    try:
        _name = str(_name)
        _name = str(_name).lower()
        article = _name
        article = article.strip()
        article = re.sub(r'[ạâẩăẳặầấãáàåäả]' , 'a' , article)
        article = re.sub(r'[đ]' , 'd' , article) 
        article = re.sub(r'[êệểễếẽề]',  'e' , article) 
        article = re.sub(r'[ịíìĩ]' , 'i' , article) 
        article = re.sub(r'[ổôộơớỏồốỡợớóòờọờõỗ]' , 'o' , article) 
        article = re.sub(r'[ùứừúủưựữũ]' , 'u' , article) 
        article = re.sub(r'[ý]' , 'y' , article) 
        article = re.sub('\s+' , ' ' , article) 
        
        article = article.replace(" ", "")
        article = re.sub(r'[^A-Za-z0-9\s]+','', article) 
        return article
    except:
        return None

def get_keys_from_json(_find = 'id',_jsons = {}):
    print(_jsons)
    _jsons = _jsons
    _keys = []
    if isinstance(_jsons, str):
        try:
            _jsons = json.loads(_jsons)
        except:
            _jsons = {}
    if isinstance(_jsons, dict):
        for key, value in _jsons.items():
            if key ==_find:
                if isinstance(value, list):
                    for _item in value:
                        _keys.append(_item)    
                else:
                    _keys.append(value)
            elif isinstance(value, dict) or isinstance(value, list):
                _keys.extend(get_keys_from_json(_find=_find, _jsons = value))
            else:
                if key ==_find:
                    _keys.append({key: value})
                else:
                    pass
    elif isinstance(_jsons, list):
        for value in _jsons:
            _keys.extend(get_keys_from_json(_find=_find, _jsons = value))
    return _keys

def utc_parse(_date_time = ''):
    import pytz
    from dateutil import parser
    dt = parser.parse(_date_time+' GMT-7') 
    t = dt.astimezone(pytz.utc).strftime('%Y-%m-%dT%H:%M:%S.%fZ') 
    return t

def NomialAndLowerKey(_str=''):
    _str = str(_str).strip()
    _str = re.sub('[^0-9a-zA-Z]+', '', _str)
    _str = _str.lower()
    return _str

def GetJsonValueByKeys(_params = [], _jsons = {}):
    try:
        resp = []
        if len(_params)==0:
            return resp
        if len(_jsons.items())==0:
            return resp
        _x = _jsons
        i = 0
        for _param in _params:
            i+=1
            if isinstance(_x, dict):
                if _param in _x.keys():
                    _x = _x[_param]
                    resp = _x
                else:
                    return []
            elif isinstance(_x, list):
                if True:
                    _resp = []
                    for _item in _x:
                        if isinstance(_item, dict):
                            if _param in _item.keys():
                                _resp.append(_item[_param])
                    if len(_resp) >0:
                        resp = _resp
                        _x = resp
                    else:
                        return []
                    pass
                else:
                    return resp
                pass
            else:
                if i == len(_params):
                    return resp
                else:
                    return []
        if isinstance(resp, list):
            return resp
        else:
            return [resp]
    except:
        return []

def GetJsonValueByKey(_param = '', _jsons = {}):
    try:
        resp = []
        if _param=='':
            return resp
        if isinstance(_jsons, dict):
            if _param in _jsons.keys():
                resp.append(_jsons[_param])
            else:
                for _item in _jsons.values():
                    resp.extend(GetJsonValueByKey(_param, _item))
        elif isinstance(_jsons, list):
            for _item in _jsons:
                resp.extend(GetJsonValueByKey(_param, _item))
        return resp
    except:
        return resp

def GetJsonsByLowerKey(_jsons = {}):
    resp = {}
    if isinstance(_jsons, dict):
        for key, value in _jsons.items():
            if isinstance(_jsons[key], dict) or isinstance(_jsons[key], list):
                resp[NomialAndLowerKey(key)] = GetJsonsByLowerKey(_jsons[key])
            else:
                resp[NomialAndLowerKey(key)] = _jsons[key]
    elif isinstance(_jsons, list):
        resp = [GetJsonsByLowerKey(_item) for _item in _jsons]
    else:
        resp = _jsons
    return resp

def GetJsonValueByLowerKeys(_params = [], _jsons = {}):
    try:
        _jsons = GetJsonsByLowerKey(_jsons)
        _params = [NomialAndLowerKey(_item) for _item in _params]
        return GetJsonValueByKeys(_params, _jsons)
    except:
        return False

def GetJsonValueByLowerKey(_param = '', _jsons = {}):
    try:
        _jsons = GetJsonsByLowerKey(_jsons)
        _param = NomialAndLowerKey(_param)
        return GetJsonValueByKey(_param, _jsons)
    except:
        return None

class DateFormatIso8601(object):
    @classmethod
    def strftime(cls, d):
        s = "%04d-%02d-%02dT%02d:%02d:%02d.%03d" % (
            d.year, d.month, d.day, d.hour, d.minute, d.second, d.microsecond / 1000)

        tzinfo = d.tzinfo
        if not tzinfo:
            return s+"Z"

        offset_seconds = tzinfo._offset.seconds
        if (offset_seconds < 0):
            s = s + "-"
        else:
            s = s + "+"

        m, sec = divmod(abs(offset_seconds), 60)
        h, m = divmod(m, 60)

        s = s + "%02d%02d" % (int(h), int(m))
        return s

    @classmethod
    def strptime(cls, line):
        try:
            year = int(line[0:4])
            month = int(line[5:7])
            day = int(line[8:10])
            hour = int(line[11:13])
            minute = int(line[14:16])
            second = int(line[17:19])
            milliseconds = 0
            try:
                milliseconds = int(line[20:23])
            except:
                pass    
            utcoffset_hours = line[23:26]
            utcoffset_minutes = line[26:28]
            d = datetime(year, month, day, hour, minute, second, milliseconds * 1000)
            return d
        except:
            try:
                year = int(line[0:4])
                month = int(line[4:6])
                day = int(line[6:8])
                hour = int(line[9:11])
                minute = int(line[11:13])
                second = int(line[13:15])
                milliseconds = 0
                try:
                    milliseconds = int(line[20:23])
                except:
                    pass    
                # utcoffset_hours = line[23:26]
                # utcoffset_minutes = line[26:28]
                d = datetime(year, month, day, hour, minute, second, milliseconds * 1000)
                return d
            except:
                return None

def GetParamsFromKeys(_keys = {}, _datas = {}):
    params = {}
    _type = str
    _format = None
    for _key, _value in _keys.items():
        if isinstance(_value, str):
            # format 'keyname':'locking_for_key'
            _x = GetJsonValueByLowerKey(str(_value), _datas)
            if len(_x)>0:
                params[_key] = _x[0]
        elif isinstance(_value, dict):
            if 'type' in _value.keys():
                _type = _value['type']
            if 'format' in _value.keys():
                _format = _value['format']
            if 'key' in _value.keys():
                # format 'keyname':{'key':'locking_for_key'}
                _x = GetJsonValueByLowerKey(str(_value['key']), _datas)
                if len(_x)>0:
                    if _type == list:
                        params[_key] = _x
                    else:
                        params[_key] = _x[0]
            elif 'keys' in _value.keys():              
                keys = _value['keys']
                if isinstance(keys, list):
                    _x = GetJsonValueByLowerKeys(keys, _datas)
                    if len(_x)>0:
                        if _type == list:
                            params[_key] = _x
                        else:
                            params[_key] = _x[0]
            
        if _key in params.keys():
            if _type == str:
                params[_key] = str(params[_key])
                if str(params[_key]).lower()=='null' or str(params[_key]).lower()=='none':
                    params[_key] = None
                if str(params[_key]).strip() =='0':
                    params[_key] = None
            elif _type == int:
                try:
                    params[_key] = int(params[_key])
                except:
                    params[_key] = None
            elif _type == float:
                try:
                    params[_key] = float(params[_key])
                except:
                    params[_key] = None
            elif _type == bool:
                try:
                    params[_key] = bool(params[_key])
                except:
                    params[_key] = None
            elif _type == datetime:
                try:
                    _temp = params[_key]
                    if isinstance(_temp, str):
                        if _format is not None:
                            params[_key] = datetime.strptime(params[_key], _format)
                        else:
                            params[_key] = DateFormatIso8601().strptime(params[_key])
                    elif isinstance(_temp,float) or isinstance(_temp,int) or isinstance(_temp, Decimal):
                        params[_key] = datetime.fromtimestamp(Decimal(params[_key]))
                    elif isinstance(_temp,datetime):
                        pass
                    else:
                        params[_key] = None
                except:
                    params[_key] = None

    if 'longitude' in params.keys() and 'latitude' in params.keys():
        _str_latlg = str(params["latitude"])+','+str(params["longitude"])
        isOK = valid_latlg(latlg=_str_latlg)
        if isOK:
            params['latlg'] = str(params["latitude"])+','+str(params["longitude"])

    if 'src_longitude' in params.keys() and 'src_latitude' in params.keys():
        _str_latlg = str(params["src_latitude"])+','+str(params["src_longitude"])
        isOK = valid_latlg(latlg=_str_latlg)
        if isOK:
            params['latlgfrom'] = str(params["src_latitude"])+','+str(params["src_longitude"])

    if 'dest_longitude' in params.keys() and 'dest_latitude' in params.keys():
        _str_latlg = str(params["dest_latitude"])+','+str(params["dest_longitude"])
        isOK = valid_latlg(latlg=_str_latlg)
        if isOK:
            params['latlgto'] = str(params["dest_latitude"])+','+str(params["dest_longitude"])

    # start_time -> event_datetime
    if 'start_time' in params.keys():
        if isinstance(params['start_time'], datetime):
            params['event_datetime'] = DateFormatIso8601().strftime(params['start_time'])

    if ('longitude' in params.keys() or 'latitude' in params.keys()) and not 'latlg' in params.keys():
        _params = {}
        for key, value in params.items():
            if key not in ['longitude','latitude']:
                _params[key] = value
        
        params = _params
    _params = {}
    for key, value in params.items():
        if value is not None:
            _params[key] = value
    params = _params
    return params

def get_date(offset =0):
    utc_offset = float(offset)*3600*24
    event_time = datetime.utcnow().timestamp()
    date = datetime.fromtimestamp(Decimal(event_time)-Decimal(utc_offset))
    yyyymmdd = date.strftime("%Y%m%d")
    return yyyymmdd

def get_hour(offset =0):
    utc_offset = float(offset)*3600
    event_time = datetime.utcnow().timestamp()
    date = datetime.fromtimestamp(Decimal(event_time)-Decimal(utc_offset))
    hh = date.strftime("%H")
    return hh

def convert_hex2ip(_hex = ''):
    _ip = '.'.join(str(int(i,16)) for i in reversed ([_hex[i:i+2] for i in range(0,len(_hex),2)]))
    return _ip

def make_model(sql = '', prefix = ''):
    table_name = None
    columns = None
    resp = {}
    filter_keywords = ["SELECT", "FROM", "GROUP BY", "ORDER BY", "WHERE", "CREATE", "TABLE"]
    sql_keywords = []
    _sql = str(sql).split((';'))[0]
    # go aheah
    _str_table = ''
    while True:
        if _sql[:1]!='(':
            _str_table +=_sql[:1]
            _sql = _sql[1:]
            if len(_sql)==0:
                break
        elif _sql[:1]=='(':
            _sql = _sql[1:]
            break
        else:
            pass
            _str_table +=_sql[:1]
            _sql = _sql[1:]
            if len(_sql)==0:
                break
    while True:
        if len(_sql)>0: 
            if _sql[-1]!=')':
                _sql = _sql[0:len(_sql)-1]
                if len(_sql)==0:
                    break
            elif _sql[-1]==')':
                _sql = _sql[0:len(_sql)-1]
                break
        else:
            _sql = _sql[0:len(_sql)-1]
            if len(_sql)==0:
                break
    _strs = str(_sql).strip().split(',')
    _strs = [re.sub('\s+',' ',str(line).strip()) for line in _strs]
    _fields = [str(re.sub('\s+',' ',str(line).strip())).split(' ') for line in _strs]

    columns = {}
    for _field in _fields:
        if len(_field)==2:
            columns[_field[0]] = _field[1]
    _strs = str(_str_table).strip().split(' ')
    _strs = [re.sub('\s+',' ',str(line).strip()) for line in _strs]
    for _str in _strs:
        if _str not in filter_keywords and len(_str)>0:
            table_name = _str
            break
    if table_name and columns:
        resp['tablename'] = table_name
        resp['columns'] = columns
        out = ''
        out += 'from sqlalchemy import Column, Integer, String, Text, Float, Boolean, Date, DateTime,Time'
        out += '\n'
        out += 'class {}(Base):'.format(prefix+ table_name)
        out += '\n'
        out += "    __tablename__ = '{}'".format(table_name)
        out += '\n'
        _type = None
        for key, value in columns.items():
            value = str(value).lower()
            if 'int' in value:
                _type = 'Integer'
            elif 'str' in value:
                _type = 'Text'
            elif 'char' in value:
                _type = 'Text'
            elif 'text' in value:
                _type = 'Text'
            elif 'datetime' in value:
                _type = 'DateTime'
            elif 'date' in value:
                _type = 'Date'
            elif 'time' in value:
                _type = 'Time'
            elif 'bool' in value:
                _type = 'Boolean'
            elif 'bol' in value:
                _type = 'Boolean'
            elif 'float' in value:
                _type = 'Float'
            elif 'real' in value:
                _type = 'Float'
            elif 'numeric' in value:
                _type = 'Float'
            else:
                _type = None
            
            if key=='id':
                out += '    {} = Column({}, primary_key=True)'.format(key, 'int')
                out += '\n'
            else:
                if _type:
                    out += '    {} = Column({})'.format(key, _type)
                    out += '\n'
            
        out += ""
        out += '\n'
        out += "    def __repr__(self):"
        out += '\n'
        out += "        return '<{} {}>'.format(self.id)".format(table_name,'{}')
        out += '\n'
        resp['out'] = out
        return resp
        pass
    else:
        print('#pass')
        return resp

def MapArrow(dg=5,  width=20, color=(29,57,66)):
    import math
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open('libs/sample.png')
    ptA = (512, 512)
    ptB = (512+512*math.sin(math.radians(dg))),(512-512*math.cos(math.radians(dg)))
    draw = ImageDraw.Draw(im)
    draw.line((ptA, ptB), width=width, fill=color)
    draw.line((ptA, ptB), width=width, fill=color)
    x0, y0 =ptA
    x1, y1 =ptB
    xb = 0.65*(x1-x0)+x0
    yb = 0.65*(y1-y0)+y0
    if x1==x0:
        vtx0 = (xb-50,yb)
        vtx1 = (xb+50, yb)
    elif y0==y1:
        vtx0 = (xb,yb+50)
        vtx1 = (xb, yb+50)
    else:
        alpha = math.atan2(y1-y0, x1-x0)-90*math.pi/180
        a=70*math.cos(alpha)
        b=70*math.sin(alpha)
        vtx0 = (xb+a,yb+b)
        vtx1 = (xb-a, yb-b)
    draw.polygon([vtx0, vtx1, ptB], fill=color)
    draw.ellipse((502,502, 522,522), fill=color)
    image = BytesIO()
    im.save(image, "PNG")
    # im.save("D:/x1.png", "PNG")
    image.getvalue()
    image = BytesIO(image.getvalue())
    file = FileStorage(stream = image, content_type = "image/png")
    file.filename = 'arrow.png'
    return file

def vincenty_inverse(point1, point2, miles=False):
    MILES_PER_KILOMETER = 0.621371
    """
    Vincenty's formula (inverse method) to calculate the distance (in
    kilometers or miles) between two points on the surface of a spheroid
    Doctests:
    >>> vincenty((0.0, 0.0), (0.0, 0.0))  # coincident points
    0.0
    >>> vincenty((0.0, 0.0), (0.0, 1.0))
    111.319491
    >>> vincenty((0.0, 0.0), (1.0, 0.0))
    110.574389
    >>> vincenty((0.0, 0.0), (0.5, 179.5))  # slow convergence
    19936.288579
    >>> vincenty((0.0, 0.0), (0.5, 179.7))  # failure to converge
    >>> boston = (42.3541165, -71.0693514)
    >>> newyork = (40.7791472, -73.9680804)
    >>> vincenty(boston, newyork)
    298.396057
    >>> vincenty(boston, newyork, miles=True)
    185.414657
    """
    # WGS 84
    a = 6378137  # meters
    f = 1 / 298.257223563
    b = 6356752.314245  # meters; b = (1 - f)a

    

    MAX_ITERATIONS = 200
    CONVERGENCE_THRESHOLD = 1e-12  # .000,000,000,001

    # short-circuit coincident points
    if point1[0] == point2[0] and point1[1] == point2[1]:
        return 0.0

    U1 = math.atan((1 - f) * math.tan(math.radians(point1[0])))
    U2 = math.atan((1 - f) * math.tan(math.radians(point2[0])))
    L = math.radians(point2[1] - point1[1])
    Lambda = L

    sinU1 = math.sin(U1)
    cosU1 = math.cos(U1)
    sinU2 = math.sin(U2)
    cosU2 = math.cos(U2)

    for iteration in range(MAX_ITERATIONS):
        sinLambda = math.sin(Lambda)
        cosLambda = math.cos(Lambda)
        sinSigma = math.sqrt((cosU2 * sinLambda) ** 2 +
                             (cosU1 * sinU2 - sinU1 * cosU2 * cosLambda) ** 2)
        if sinSigma == 0:
            return 0.0  # coincident points
        cosSigma = sinU1 * sinU2 + cosU1 * cosU2 * cosLambda
        sigma = math.atan2(sinSigma, cosSigma)
        sinAlpha = cosU1 * cosU2 * sinLambda / sinSigma
        cosSqAlpha = 1 - sinAlpha ** 2
        try:
            cos2SigmaM = cosSigma - 2 * sinU1 * sinU2 / cosSqAlpha
        except ZeroDivisionError:
            cos2SigmaM = 0
        C = f / 16 * cosSqAlpha * (4 + f * (4 - 3 * cosSqAlpha))
        LambdaPrev = Lambda
        Lambda = L + (1 - C) * f * sinAlpha * (sigma + C * sinSigma *
                                               (cos2SigmaM + C * cosSigma *
                                                (-1 + 2 * cos2SigmaM ** 2)))
        if abs(Lambda - LambdaPrev) < CONVERGENCE_THRESHOLD:
            break  # successful convergence
    else:
        return None  # failure to converge

    uSq = cosSqAlpha * (a ** 2 - b ** 2) / (b ** 2)
    A = 1 + uSq / 16384 * (4096 + uSq * (-768 + uSq * (320 - 175 * uSq)))
    B = uSq / 1024 * (256 + uSq * (-128 + uSq * (74 - 47 * uSq)))
    deltaSigma = B * sinSigma * (cos2SigmaM + B / 4 * (cosSigma *
                 (-1 + 2 * cos2SigmaM ** 2) - B / 6 * cos2SigmaM *
                 (-3 + 4 * sinSigma ** 2) * (-3 + 4 * cos2SigmaM ** 2)))
    s = b * A * (sigma - deltaSigma)

    s /= 1000  # meters to kilometers
    if miles:
        s *= MILES_PER_KILOMETER  # kilometers to miles

    return round(s, 6)

vincenty = vincenty_inverse

def get_bearing(lat1, long1, lat2, long2):
    dLon = (long2 - long1)
    x = math.cos(math.radians(lat2)) * math.sin(math.radians(dLon))
    y = math.cos(math.radians(lat1)) * math.sin(math.radians(lat2)) - math.sin(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.cos(math.radians(dLon))
    brng = numpy.arctan2(x,y)
    brng = numpy.degrees(brng)
    if brng < 0: brng+= 360
    return brng

def GetDistanceAndBeaing(p1, p2, starttime = None, endtime = None):
    try:
        resp = []
        resp.append(vincenty(p1, p2)*1000)
        resp.append(round(get_bearing(p1[0], p1[1], p2[0], p2[1]),4))
        if starttime<endtime:
            total_hours = (endtime - starttime)/3600
        if starttime is not None and endtime is not None:
            try:
                if starttime<endtime:
                    total_hours = (endtime - starttime)/3600
                resp.append(round(resp[0]/total_hours/1000,4))
                # print(resp[0]/total_hours/1000)
            except:
                pass
        return resp
    except Exception as e:
        # print(msgBuff.payload)
        if hasattr(e, 'message'):
            t_msg = str(e.message)
        else:
            t_msg = str(e)
        print('error', t_msg)
        return None

