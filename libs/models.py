import json
import jsonpickle
from datetime import datetime


__author__ = 'osb holding jsc'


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
            if not line:
                return None
            import dateutil
            print('--------------------',line)
            d = dateutil.parser.isoparse(line)
            return d


class serializable(object):
    def __init__(self, name=None, type=None, date_format=DateFormatIso8601):
        self.name = name
        self.type = type
        self.date_format = date_format

    def __call__(self, method):
        # if hasattr(method, 'func_dict'):
        # print(method)
        # print('------------------')
        
        # method.func_dict['serializable'] = self
        # change from func_dict to __dict__
        method.__dict__['serializable'] = self
        

        
        return method


class DefaultObject(object):
    def __init__(self):
        super(DefaultObject, self).__init__()
        self._field_map = dict()

    def __str__(self):
        s = u"%s {" % type(self).__name__
        first = True
        property_names = [p for p in dir(type(self)) if isinstance(getattr(type(self), p), property)]
        for k in property_names:
            if not first:
                s += u", "
            else:
                first = False

            v = getattr(self, k)
            if isinstance(v, list):
                s += u"%s=[" % k
                f = True
                for o in v:
                    if not f:
                        s += u", "
                    f = False
                    s += u"%s" % o
                s += u"]"
            elif isinstance(v, str):
                s += k + u"=\"" + v + u"\""
            else:
                s += str(k) + u"=" + str(v)

        s += u"}"

        return s

    def get_value(self, serializable, o):
        if not isinstance(o, datetime):
            return o
        date_format = DateFormatIso8601
        if serializable and serializable.date_format:
            date_format = serializable.date_format

        return date_format.strftime(o)

    @classmethod
    def set_value(cls, field_name, serializable, o, v):
        setattr(o, field_name, cls.deserialize(field_name, serializable, v))

    @classmethod
    def deserialize(cls, field_name, serializable, v):
        if isinstance(v, list):
            # modify by LamVT
            return v
            # End of modify
            res = []
            for o in v:
                print(o)
                res.append(cls.deserialize(None, serializable, o))
            return res

        if isinstance(v, dict):
            if serializable.type == str:
                return str(v)
            if serializable.type == dict:
                return v
            o = serializable.type()
            for p in dir(type(o)):
                attr = getattr(type(o), p)
                if not isinstance(attr, property):
                    continue
                # change from func_dict to __dict__
                serializable = attr.fget.__dict__['serializable']
                k = serializable.name
                if not k:
                    k = attr.fget.__name__
                v1 = v.get(k)

                type(o).set_value(p, serializable, o, v1)

            return o

        if field_name and cls.isdate(field_name):
            date_format = DateFormatIso8601
            if serializable and serializable.date_format:
                date_format = serializable.date_format
            return date_format.strptime(v)
        if isinstance(v, str):
            return v

        return v

    def to_dict(self):
        dict = {}
        for p in dir(type(self)):
            attr = getattr(type(self), p)
            if not isinstance(attr, property):
                continue
            # change from func_dict to __dict__
            serializable = attr.fget.__dict__['serializable']
            k = serializable.name
            if not k:
                k = attr.fget.__name__
            attr1 = getattr(self, p)

            # Do not serialize None values
            if attr1 is None:
                continue

            if isinstance(attr1, list):
                dict[k] = []
                for a in attr1:
                    if hasattr(a, "to_dict"):
                        dict[k].append(a.to_dict())
                    else:
                        dict[k].append(self.get_value(serializable, a))
            else:
                if hasattr(attr1, "to_dict"):
                    attr_dict = attr1.to_dict()
                else:
                    attr_dict = self.get_value(serializable, attr1)

                if hasattr(attr_dict, "__len__") and len(attr_dict) is 1 and k in attr_dict:
                    attr_dict = attr_dict[k]

                dict[k] = attr_dict

        return dict

    def to_JSON(self):
        return jsonpickle.encode(self.to_dict(), unpicklable=False)

    @classmethod
    def isdate(cls, fieldName):
        attr = getattr(cls, fieldName)
        # from func_dict to __dict__
        serializable = attr.fget.__dict__['serializable']
        is_date = serializable and (serializable.type == datetime)
        if not is_date:
            return False

        return is_date

    def get_field_value(self, field_name):
        return self._field_map.get(field_name)

    def set_field_value(self, field_name, field_value):
        self._field_map[field_name] = field_value

    @classmethod
    def from_JSON(cls, s):
        from oWaveE.models import ListObject
        # vals = json.JSONDecoder().decode(s)
        if isinstance(s, str):
            vals = json.loads(s)
        elif isinstance(s, bytes):
            vals = json.loads(s.decode('utf8'))
        elif isinstance(s, dict):
            vals = json.loads(json.dumps(s))
        elif isinstance(s, list):
            vals = json.loads(json.dumps(s))
        else:
            vals = json.loads(s.decode('utf8'))

        if vals == None:
            return None

        o = cls()
        for p in dir(type(o)):
            attr = getattr(type(o), p)
            if not isinstance(attr, property):
                continue
            # change from func_dict to __dict__
            serializable = attr.fget.__dict__['serializable']
            k = serializable.name
            if isinstance(serializable.type, ListObject):
                v = serializable.type.from_JSON(vals.get(k))
                setattr(o, p, v)
            else:
                if not k:
                    k = attr.fget.__name__
                if isinstance(vals, list):
                    return vals
                v = vals.get(k)
                cls.set_value(p, serializable, o, v)

        return o

class ListObject(object):
    def __init__(self, _cls):
        super(ListObject, self).__init__()
        self._cls = _cls
        self._list = []
    def from_JSON(self, s):
        _cls = self._cls
        if not isinstance(_cls, DefaultObject):
            self._list = []
            return None
        if isinstance(s, str):
            vals = json.loads(s)
        elif isinstance(s, bytes):
            vals = json.loads(s.decode('utf8'))
        elif isinstance(s, dict):
            vals = json.loads(json.dumps(s))
        elif isinstance(s, list):
            vals = json.loads(json.dumps(s))
        else:
            return None
            # vals = json.loads(s.decode('utf8'))
        if vals == None or not isinstance(vals, list):
            return None
        resp = []
        for val in vals:
            _resp = _cls.from_JSON(val)
            if _resp:
                resp.append(_resp)
        self._list = resp
        return resp
    def to_JSON(self):
        return jsonpickle.encode(self._list, unpicklable=False)
        pass
        
# Only for CIM
class DefaultObjectExtended(DefaultObject):
    # extended, non-standard attributes
	# repeated ExtendedAttribute extendedAttributes = 1000;
    @property
    @serializable(name="extendedAttributes", type=list)
    def extendedAttributes(self):
        """
        Property is of type: unicode
        """
        return self.get_field_value("extendedAttributes")

    @extendedAttributes.setter
    def extendedAttributes(self, extendedAttributes):
        """
        Property is of type: unicode
        """
        self.set_field_value("extendedAttributes", extendedAttributes)
    
    def set_extendedAttributes(self, extendedAttributes):
        self.extendedAttributes = extendedAttributes
        return self

    # extended, non-standard attributes
	# repeated GenericEntity extendedEntities = 1001;
    @property
    @serializable(name="extendedEntities", type=list)
    def extendedEntities(self):
        """
        Property is of type: unicode
        """
        return self.get_field_value("extendedEntities")

    @extendedEntities.setter
    def extendedEntities(self, extendedEntities):
        """
        Property is of type: unicode
        """
        self.set_field_value("extendedEntities", extendedEntities)
    
    def set_extendedEntities(self, extendedEntities):
        self.extendedEntities = extendedEntities
        return self
	
    # extended, non-standard attributes
    # repeated GenericParticipant genericParticipants = 1002;
    @property
    @serializable(name="genericParticipants", type=list)
    def genericParticipants(self):
        """
        Property is of type: unicode
        """
        return self.get_field_value("genericParticipants")

    @genericParticipants.setter
    def genericParticipants(self, genericParticipants):
        """
        Property is of type: unicode
        """
        self.set_field_value("genericParticipants", genericParticipants)
    
    def set_genericParticipants(self, genericParticipants):
        self.genericParticipants = genericParticipants
        return self
	
    # extended, non-standard attributes
    # repeated string comment = 1003;
    @property
    @serializable(name="comment", type=list)
    def comment(self):
        """
        Property is of type: unicode
        """
        return self.get_field_value("comment")

    @comment.setter
    def comment(self, comment):
        """
        Property is of type: unicode
        """
        self.set_field_value("comment", comment)
    
    def set_comment(self, comment):
        self.comment = comment
        return self
    pass