from app import app, db
app.app_context().push()
from app.models import *
def generate_city_district_town_dict(file_name, file_out):
    import xlrd
    wb = xlrd.open_workbook(file_name)
    ws = wb.sheet_by_index(0)
    headers = ["Mã", "Tên", "Tên Tiếng Anh", "Cấp", "MãQH", "Quận Huyện", "Mã TP", "Tỉnh TP"]
    rs = {}
    COL = {
        "town_id": 0,
        "town_name": 1,
        "district_id": 4,
        "district_name": 5,
        "city_id": 6,
        "city_name": 7
    }
    values = {
        "town_id": 0,
        "town_name": 1,
        "district_id": 4,
        "district_name": 5,
        "city_id": 6,
        "city_name": 7
    }
    row_start_at = 1
    for row in range(row_start_at, ws.nrows):
        for value in values:
            try:
                values[value] = int(ws.cell(row, COL[value]).value)
            except:
                values[value] = str(ws.cell(row, COL[value]).value)
        if values["city_name"] not in rs:
            rs[values["city_name"]] = {}
        rs[values["city_name"]]["id"] = values["city_id"]
        if values["district_name"] not in rs[values["city_name"]]:
            rs[values["city_name"]][values["district_name"]] = {}
        rs[values["city_name"]][values["district_name"]]["id"] = values["district_id"]
        rs[values["city_name"]][values["district_name"]][values["town_name"]] = {}
        rs[values["city_name"]][values["district_name"]][values["town_name"]]["id"] = values["town_id"]
    import json
    str_rs = json.dumps(rs)
    with open(file_out, 'w') as file:
        file.write(str_rs)
    return rs
def init_city_district_town(file_name):
    from app.models import scCountry

    country = scCountry(name="Việt Nam")
    try:
        db.session.add(country)
        db.session.commit()
    except Exception as ex:
        print(ex)
        db.session.rollback()
    import xlrd
    wb = xlrd.open_workbook(file_name)
    ws = wb.sheet_by_index(0)
    headers = ["Mã", "Tên", "Tên Tiếng Anh", "Cấp", "MãQH", "Quận Huyện", "Mã TP", "Tỉnh TP"]
    COL = {
        "town_id": 0,
        "town_name": 1,
        "district_id": 4,
        "district_name": 5,
        "city_id": 6,
        "city_name": 7
    }
    values = {
        "town_id": 0,
        "town_name": 1,
        "district_id": 4,
        "district_name": 5,
        "city_id": 6,
        "city_name": 7
    }
    row_start_at = 1
    from app.models import scCityProvince, scDistrict, scTown
    for row in range(row_start_at, ws.nrows):
        for value in values:
            try:
                values[value] = int(ws.cell(row, COL[value]).value)
            except:
                values[value] = str(ws.cell(row, COL[value]).value)
        city = scCityProvince(id=values["city_id"], name=values["city_name"])
        try:
            db.session.add(city)
            db.session.commit()
        except Exception as ex:
            db.session.rollback()
            # raise Exception(ex)
        district = scDistrict(id=values["district_id"], name=values["district_name"], id_city=values["city_id"])
        try:
            db.session.add(district)
            db.session.commit()
        except Exception as ex:
            db.session.rollback()
            # raise Exception(ex)
        town = scTown(id=values["town_id"], name=values["town_name"], id_district=values["district_id"])
        try:
            db.session.add(town)
            db.session.commit()
        except Exception as ex:
            db.session.rollback()

def cangkml(src = 'cangkml.kml'):
    import xml.dom.minidom as md 
    from kml2geojson import build_feature_collection
    f = open(src,'rb')
    kml = md.parseString(f.read()) 
    get = build_feature_collection(kml)
    if 'features' in get:
        features = get['features']
        places = []
        for place in features:
            params = {}
            # {'OBJECTID': '46', 'f_code': 'HC03', 'Ten_Cang': 'Sa Ký', 'Loai': 'Cảng Biển'}
            p_properties = place['properties']
            # {'type': 'Point', 'coordinates': [108.68397410300003, 15.486921094000081]}
            p_geometry = place['geometry']
            if 'Ten_Cang' in p_properties:
                params = {}
                params['OBJECTID'] = p_properties['OBJECTID']
                params['f_code'] = p_properties['f_code']
                params['Ten_Cang'] = p_properties['Ten_Cang']
                params['Loai'] = p_properties['Loai']
                params['longitude'] = p_geometry['coordinates'][0]
                params['latitude'] = p_geometry['coordinates'][1]
                places.append(params)
        print(places)
        from app.models import scPort
        pc = scPort.query.count()
        if pc==0:
            for params in places:
                port = scPort(
                    id=int(params["OBJECTID"]), 
                    name=params["Ten_Cang"], 
                    longitude =float(params["longitude"]),
                    latitude =float(params["latitude"]),
                    type=params["f_code"]+'  '+params["Loai"]
                )
                try:
                    db.session.add(port)
                    db.session.commit()
                except Exception as ex:
                    db.session.rollback()

            pass




    

    pass

class init_db:
    # 
    domains = []
    domains = ['task_status', 'action_type', 'contact_type', 'contract_status', 'inf_status']
    sub_domains = {}
    sub_domains['task_status'] = ['Cần làm', 'Đang thực hiện', 'Hoàn thành', 'Lưu trữ']
    sub_domains['action_type'] = ['Sửa chữa', 'Thay thế', 'Kiểm tra', 'Bảo dưỡng']
    sub_domains['contract_status'] = ['Chưa có hiệu lực', 'Có hiệu lực', 'Hết hiệu lực']
    sub_domains['contact_type'] = ['Hợp đồng dịch vụ','Hợp đồng dịch vụ & thuê thiết bị','Hợp đồng dịch vụ & mua thiết bị','Hợp đồng thuê thiết bị','Hợp đồng mượn thiết bị','Hợp đồng hợp tác','Hợp đồng dịch vụ','Hợp đồng khác']
	# trạng thái tài sản, thiết bị
    sub_domains['inf_status']= ['bình thường', 'chưa sử dụng', 'hủy bỏ', 'hỏng', 'bảo hành']
	
    categories = ['sc_nas','sc_ne']
    sub_categories = {}
    sub_categories['sc_ne'] = ['MODEM','BUC','LNB', 'SWITCH', 'ANTENNA','ACCESSORIES']
    sub_categories['sc_nas'] = ['HUB','', 'Nhà trạm', 'Kho', 'Cột', 'Cống bể']

    # nhà cung cấp
    vendors = ['iDirect', 'NDsatcom', 'Ericsson','Huawei', 'Nokia']
	
	# Các đơn vị kinh doanh và kỹ thuật nội bộ
    internal_units_bizs = ['seacom', 'Trung tâm DVVVT','TH1', 'TH2','TH3','HighTech']
    internal_units_tecs = ['HUB Vũng Tàu', 'Hub Kỳ Sơn', 'Phòng kỹ thuật seacom', 'Trung tâm R&D']
    external_units = ['Viettel', 'VNPT', 'Eutelsat', 'vinasat', 'KoreaSat']

    def init(self):
        # add MapDomain
        for (index, domain_name) in enumerate(self.domains):
            domain = scDomain.query.filter_by(name=domain_name).limit(1).first()
            if domain is not None:
                domain.name = domain_name
                db.session.commit()
            else:
                db.session.add(scDomain(name=domain_name))
                db.session.commit()
        # add scDomainItem
        for sc_domain_name in self.sub_domains:
            domain_id = scDomain.query.filter_by(name=sc_domain_name).limit(1).first().id
            for sc_domain_item_name in self.sub_domains[sc_domain_name]:
                domain_item = scDomainItem.query.filter_by(name=sc_domain_item_name).limit(1).first()
                if domain_item is None:
                    print(sc_domain_item_name, domain_id)
                    db.session.add(scDomainItem(name=sc_domain_item_name, sc_domain_id=domain_id))
                    db.session.commit()
                else:
                    domain_item.name = sc_domain_item_name
                    db.session.commit()
        # add MapCategory
        for (index, category_name) in enumerate(self.categories):
            category = scCategory.query.filter_by(name=category_name).first()
            if category is not None:
                category.name = category_name
                db.session.commit()
            else:
                db.session.add(scCategory(name=category_name))
                db.session.commit()

        # add scSubCategory
        for sc_category_name in self.sub_categories:
            category_id = scCategory.query.filter_by(name=sc_category_name).limit(1).first().id
            for sub_category_name in self.sub_categories[sc_category_name]:
                sub_category = scSubCategory.query.filter_by(name=sub_category_name).limit(1).first()
                if sub_category is None:
                    db.session.add(scSubCategory(name=sub_category_name, sc_category_id=category_id))
                    db.session.commit()
                else:
                    sub_category.name = sub_category_name
                    sub_category.sc_category_id = category_id
                    db.session.commit()
        # add MapVendor
        for (index, vendor_name) in enumerate(self.vendors):
            vendor = scVendor.query.filter_by(name=vendor_name).first()
            if vendor is not None:
                vendor.name = vendor_name
                db.session.commit()
            else:
                db.session.add(scVendor(name=vendor_name))
                db.session.commit()
        # add MapUnitTec
        for (index, tec_unit_name) in enumerate(self.internal_units_tecs):
            tec_unit = scUnitTec.query.filter_by(name=tec_unit_name).first()
            if tec_unit is not None:
                tec_unit.name = tec_unit_name
                db.session.commit()
            else:
                db.session.add(scUnitTec(name=tec_unit_name))
                db.session.commit()
        # add MapUnitBiz
        for (index, biz_unit_name) in enumerate(self.internal_units_bizs):
            biz_unit = scUnitBiz.query.filter_by(name=biz_unit_name).first()
            if biz_unit is not None:
                biz_unit.name = biz_unit_name
                db.session.commit()
            else:
                db.session.add(scUnitBiz(name=biz_unit_name))
                db.session.commit()
        # add MapExternalUnit
        for (index, external_unit_name) in enumerate(self.external_units):
            external_unit = scExternalUnit.query.filter_by(name=external_unit_name).first()
            if external_unit is not None:
                external_unit.name = external_unit_name
                db.session.commit()
            else:
                db.session.add(scExternalUnit(name=external_unit_name))
                db.session.commit()

    def reset(self):
        pass
if __name__ == '__main__':
    import sys
    args = sys.argv
    print(args)
    if len(args) > 1:
        index = 1
        arg = args[index]
        if arg == '1':
            # init_account()
            pass
        if arg == '2':
            file = os.path.join('./vietnam-zone.xls')
            init_city_district_town(file)
        if arg == '3':
            init_db().init()
        if arg =='4':
            cangkml()
    else:
        pass
        # init_account()
    # init_city_district_town('vietnam-zone.xls')
    init_db().init()
    # cangkml()
    # generate_city_district_town_dict('vietnam-zone.xls', 'city_distric_town.json')

