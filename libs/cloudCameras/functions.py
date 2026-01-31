from auth.models import Parameters

def getPermissions(name=None):
    resp = []
    if name is None:
        return resp
    try:
        item =  Parameters.query.filter_by(name=str(name)).first()
        if item is not None:
            value = item.value
            resp = str(value).split(',')
    except Exception as e:
        if hasattr(e, 'message'):
            msg = e.message
        else:
            msg = str(e)
        print(msg)
    return resp

def getCode(_str = 'CODE_'):
    from app import db
    _str = str(_str).lower()
    x = Parameters.query.filter_by(name = _str).first()
    if not x:
        x = Parameters()
        x.name = _str
        x.value = str(0)
        db.session.add(x)
        db.session.commit()
    _value = int(x.value)+1
    x.value = _value
    db.session.commit()
    return _value

