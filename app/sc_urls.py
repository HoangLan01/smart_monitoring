from flask import Blueprint, render_template, flash, redirect, url_for, request, send_file, send_from_directory, session, Response
from flask_login import current_user, login_user
from flask_login import login_required
#  for quick build seacpm app
from flask_wtf import FlaskForm
from sqlalchemy import DateTime, and_, or_
from wtforms import StringField, PasswordField, BooleanField, SubmitField, TextAreaField, SelectField, DateTimeField, DateField, FloatField, HiddenField, IntegerField
from wtforms.validators import ValidationError, DataRequired, Email, EqualTo, Length, Regexp
from flask_wtf.file import FileField, FileAllowed, FileRequired
# end 
from wtforms import widgets, SelectMultipleField, HiddenField
class MultiCheckboxField(SelectMultipleField):
    widget = widgets.ListWidget(prefix_label=False)
    option_widget = widgets.CheckboxInput()



import os, re
from pathlib import Path
from app import app, db
from auth.models import User
# from app.api_urls import action
ALLOWED_EXTENSIONS = ['txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif']
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# from wtforms_sqlalchemy.orm import model_form
from flask_paginate import Pagination, get_page_args

root_save_path = ''
try:
    root_save_path = os.path.abspath(os.path.dirname(__file__))
    root_save_path = Path(root_save_path).parent
except:
    root_save_path = os.getcwd()

from flask import jsonify

sc_blueprint = Blueprint('sc', __name__,)

@sc_blueprint.route('/')
def index():
    resp = {
        'resp': True
    }
    return jsonify(resp)


# -------------------------------------------------------------------------------
# Temlate for update and list one table
# -------------------------------------------------------------------------------
@sc_blueprint.route('/empty/<int:id>', methods=['GET', 'POST'])
@login_required
def empty(id):
    from app.models import scEmpty
    class xEmpty(scEmpty):
        pass

    class EmptyForm(FlaskForm):
        field1 = StringField('field1', validators=[Length(min=2, max=140)])
        field2 = StringField('field2', validators=[Length(min=2, max=140)])
        submit = SubmitField('Submit')
    i_id = int(id)
    form = EmptyForm()
    if int(i_id) == 0:
        if form.validate_on_submit():
            try:
                o_new = xEmpty()
                form.populate_obj(o_new)
                db.session.add(o_new)
                db.session.commit()
                id = o_new.id
                return redirect(url_for('sc.empty', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.empty', id=id))
        return render_template('sc_empty.html', form=form, back_url = url_for('sc.emptys'), caption = 'Seacom Empty')
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        if form.validate_on_submit():
            try:
                form.populate_obj(o_current)
                db.session.commit()
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        form = EmptyForm(obj=o_current)
    return render_template('sc_empty.html', form=form, back_url = url_for('sc.emptys'), caption = 'Seacom Empty ' + str(id), )

@sc_blueprint.route('/emptys', methods=['GET', 'POST'])
@login_required
def emptys():
    from app.models import scEmpty
    class xEmpty(scEmpty):
        pass
    from app.forms import EmptyForm
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    o_items = xEmpty.query.order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_emptys.html', o_items = o_items.items, caption = 'Emptys List', pagination = pagination, edit_url = 'sc.empty')

# -------------------------------------------------------------------------------
# Ship owner
# -------------------------------------------------------------------------------
@sc_blueprint.route('/shipowner/<int:id>', methods=['GET', 'POST'])
@login_required
def shipowner(id):
    from app.models import scShipOwner, scMember
    class xEmpty(scShipOwner):
        pass

    class EmptyForm(FlaskForm):
        full_name = StringField('Full Name', validators=[Length(min=2, max=140)])
        id_number = StringField('ID number')
        address = StringField('address')
        sc_member_id = SelectField('sc_member_id', choices=[], coerce=int)
        submit = SubmitField('Submit')

    i_id = int(id)
    form = EmptyForm()
    scMembers = scMember.query.all()
    form.sc_member_id.choices = [(g.id, g.username) for g in scMembers]
    o_current = None
    if int(i_id) == 0:
        if form.validate_on_submit():
            try:
                o_new = xEmpty()
                form.populate_obj(o_new)
                db.session.add(o_new)
                db.session.commit()
                o_new.save_entityComplex()
                db.session.commit()
                id = o_new.id
                return redirect(url_for('sc.shipowner', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.shipowner', id=id))
        return render_template('sc_shipowner.html', form=form, back_url = url_for('sc.shipowners'), caption = 'Company/Seacom shipowner')
    if int(i_id) != 0:
        
        o_current = xEmpty.query.filter_by(id=id).first()
        if form.validate_on_submit():
            try:
                form.populate_obj(o_current)
                o_current.save_entityComplex()
                db.session.commit()
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
            if form.validate_on_submit():
                form.populate_obj(o_current)
                db.session.commit()
        form = EmptyForm(obj=o_current)
        o_current = o_current
        form.sc_member_id.choices = [(g.id, g.username) for g in scMembers]
    return render_template('sc_shipowner.html', form=form, back_url = url_for('sc.shipowners'), caption = 'Company/Seacom shipowner ' + str(id), o_current = o_current )

@sc_blueprint.route('/shipowners', methods=['GET', 'POST'])
@login_required
def shipowners():
    from app.models import scShipOwner
    class xEmpty(scShipOwner):
        pass
    from app.forms import EmptyForm
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    per_page = 25*160
    o_items = xEmpty.query.order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_shipowners.html', o_items = o_items.items, caption = 'Companies/Seacom Ship Owner List', pagination = pagination, edit_url = 'sc.shipowner')

# -------------------------------------------------------------------------------
# sc Ship
# -------------------------------------------------------------------------------
@sc_blueprint.route('/ship/<int:id>', methods=['GET', 'POST'])
@login_required
def ship(id):
    from app.models import scShip, scCaptain, scShipOwner
    class xEmpty(scShip):
        pass

    class EmptyForm(FlaskForm):
        ship_name = StringField('ship_name', validators=[Length(min=2, max=140)])
        imo = StringField('imo number')
        mmsi = StringField('mmsi number')
        callsign = StringField('Callsign')
        register_number = StringField('register_number')
        sc_shipowner_id = SelectField('Ship Owner', choices=[], coerce=int)
        sc_captain_id = SelectField('Captain', choices=[], coerce=int)
        submit = SubmitField('Submit')

    i_id = int(id)
    form = EmptyForm()
    ShipOwners = scShipOwner.query.all()
    form.sc_shipowner_id.choices = [(g.id, g.full_name) for g in ShipOwners]
    scCaptains = scCaptain.query.all()
    form.sc_captain_id.choices = [(g.id, g.full_name) for g in scCaptains]
    o_current = xEmpty()
    if int(i_id) == 0:
        if form.validate_on_submit():
            try:
                o_new = xEmpty()
                form.populate_obj(o_new)
                db.session.add(o_new)
                db.session.commit()
                o_new.save_entityComplex()
                db.session.commit()
                id = o_new.id
                return redirect(url_for('sc.ship', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.ship', id=id))
        return render_template('sc_ship.html', form=form, back_url = url_for('sc.ships'), caption = 'Add New Seacom Ship/Vessel',  o_current= o_current )
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        
        print('hhee',o_current.sc_shipowner_id)
        if form.validate_on_submit():
            try:
                form.populate_obj(o_current)
                o_current.save_entityComplex()
                db.session.commit()
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            
        form = EmptyForm(obj=o_current)
        ShipOwners = scShipOwner.query.all()
        form.sc_shipowner_id.choices = [(g.id, g.full_name) for g in ShipOwners]
        form.sc_shipowner_id.data = o_current.sc_shipowner_id
        scCaptains = scCaptain.query.all()
        form.sc_captain_id.choices = [(g.id, g.full_name) for g in scCaptains]

    return render_template('sc_ship.html', form=form, back_url = url_for('sc.ships'), caption = 'Seacom Ship ' + str(id), o_current= o_current )

@sc_blueprint.route('/ships', methods=['GET', 'POST'])
@login_required
def ships():
    from app.models import scShip
    class xEmpty(scShip):
        pass
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    per_page = 25*160
    o_items = xEmpty.query.order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_ships.html', o_items = o_items.items, caption = 'Ship List', pagination = pagination, edit_url = 'sc.ship')

# -------------------------------------------------------------------------------
# Captain for update and list one table
# -------------------------------------------------------------------------------
@sc_blueprint.route('/captain/<int:id>', methods=['GET', 'POST'])
@login_required
def captain(id):
    from app.models import scCaptain, scMember
    class xEmpty(scCaptain):
        pass

    class EmptyForm(FlaskForm):
        full_name = StringField('full_name', validators=[Length(min=2, max=140)])
        id_number = StringField('id_number')
        address = StringField('address')
        sc_member_id = SelectField('sc_member_id', choices=[], coerce=int)
        submit = SubmitField('Submit')

    i_id = int(id)
    form = EmptyForm()
    scMembers = scMember.query.all()
    form.sc_member_id.choices = [(g.id, g.username) for g in scMembers]
    if int(i_id) == 0:
        if form.validate_on_submit():
            o_new = xEmpty()
            form.populate_obj(o_new)
            db.session.add(o_new)
            db.session.commit()
            id = o_new.id
            return redirect(url_for('sc.captain', id=id))
        return render_template('sc_captain.html', form=form, back_url = url_for('sc.captains'), caption = 'Seacom Captain')
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        if form.validate_on_submit():
            form.populate_obj(o_current)
            db.session.commit()
        form = EmptyForm(obj=o_current)
        form.sc_member_id.choices = [(g.id, g.username) for g in scMembers]
    return render_template('sc_captain.html', form=form, back_url = url_for('sc.captains'), caption = 'Seacom Captain ' + str(id), )

@sc_blueprint.route('/captains', methods=['GET', 'POST'])
@login_required
def captains():
    from app.models import scCaptain
    class xEmpty(scCaptain):
        pass
    from app.forms import EmptyForm
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    per_page = 25*160
    o_items = xEmpty.query.order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_captains.html', o_items = o_items.items, caption = 'Captains List', pagination = pagination, edit_url = 'sc.captain')

# -------------------------------------------------------------------------------
# Seacom Box for update and list one table
# -------------------------------------------------------------------------------
@sc_blueprint.route('/box/<int:id>', methods=['GET', 'POST'])
@login_required
def box(id):
    from app.models import scBox, scShip, scTelephone, scContract
    class xEmpty(scBox):
        pass

    class EmptyForm(FlaskForm):
        seacom_id = StringField('seacom_id', validators=[Length(min=2, max=140)])
        manu_date = DateField('manu_date', format='%Y-%m-%d')
        warranty_startdate = DateField('warranty_startdate', format='%Y-%m-%d')
        warranty_enddate = DateField('warranty_enddate', format='%Y-%m-%d')
        warranty_valid = BooleanField('warranty_valid')
        gps_infor = StringField('gps_infor')
        iq_infor = StringField('iq_infor')
        media_infor = StringField('media_infor')
        ipaddr_infor = StringField('ipaddr_infor')
        submit = SubmitField('Submit')
        sc_ship_id = SelectField('sc_ship_id', choices=[], coerce=int)
        sc_telephone_id = SelectField('sc_telephone_id', choices=[], coerce=int)
        sc_contract_id = SelectField('sc_contract_id', choices=[], coerce=int)
        submit = SubmitField('Submit')

    i_id = int(id)
    form = EmptyForm()
    o_current = xEmpty()
    
    scShips = scShip.query.all()
    choices = [(g.id, g.ship_name) for g in scShips]
    choices.insert(0,(-1,'No choice'))
    form.sc_ship_id.choices = choices

    scTelephones = scTelephone.query.all()
    choices = [(g.id, g.telephone_number) for g in scTelephones]
    choices.insert(0,(-1,'No choice'))
    form.sc_telephone_id.choices = choices

    scContracts = scContract.query.all()
    choices = [(g.id, g.code) for g in scContracts]
    choices.insert(0,(-1,'No choice'))
    form.sc_contract_id.choices = choices

    if int(i_id) == 0:
        print('submit box')
        if request.method == 'GET':
            from datetime import datetime
            from time import strftime, localtime
            form.manu_date.data = datetime.now()
            form.warranty_startdate.data = datetime.now()
            form.warranty_enddate.data = datetime.now()

            
        if form.validate_on_submit():
            if form.sc_ship_id.data ==-1:
                form.sc_ship_id.data = None
            if form.sc_telephone_id.data ==-1:
                form.sc_telephone_id.data = None
            if form.sc_contract_id.data ==-1:
                form.sc_contract_id.data = None
            try:
                o_new = xEmpty()
                form.populate_obj(o_new)
                db.session.add(o_new)
                db.session.commit()
                o_new.save_entityComplex()
                db.session.commit()
                id = o_new.id
                return redirect(url_for('sc.box', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.box', id=id))
        else:
            pass
            # t_msg = 'no valid'
            # flash('After val Errors:' + str(form.errors))
            # print('no valid')
        return render_template('sc_box.html', form=form, back_url = url_for('sc.boxs'), caption = 'Seacom Box', o_current= o_current)
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        if form.validate_on_submit():
            if form.sc_ship_id.data ==-1:
                form.sc_ship_id.data = None
            if form.sc_telephone_id.data ==-1:
                form.sc_telephone_id.data = None
            if form.sc_contract_id.data ==-1:
                form.sc_contract_id.data = None
            try:
                form.populate_obj(o_current)
                o_current.save_entityComplex()
                db.session.commit()
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        form = EmptyForm(obj=o_current)
        scShips = scShip.query.all()
        choices = [(g.id, g.ship_name) for g in scShips]
        choices.insert(0,(-1,'No choice'))
        form.sc_ship_id.choices = choices
        scTelephones = scTelephone.query.all()
        choices = [(g.id, g.telephone_number) for g in scTelephones]
        choices.insert(0,(-1,'No choice'))
        form.sc_telephone_id.choices = choices
        scContracts = scContract.query.all()
        choices = [(g.id, g.code) for g in scContracts]
        choices.insert(0,(-1,'No choice'))
        form.sc_contract_id.choices = choices
        
    return render_template('sc_box.html', form=form, back_url = url_for('sc.boxs'), caption = 'Seacom Box ' + str(id), o_current= o_current)

@sc_blueprint.route('/boxs', methods=['GET', 'POST'])
@login_required
def boxs():
    from app.models import scBox
    class xEmpty(scBox):
        pass
    from app.forms import EmptyForm
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    per_page = 25*160
    o_items = xEmpty.query.order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_boxs.html', o_items = o_items.items, caption = 'Seacom Box List', pagination = pagination, edit_url = 'sc.box')

# -------------------------------------------------------------------------------
# Telephone for update and list one table
# -------------------------------------------------------------------------------
@sc_blueprint.route('/telephone/<int:id>', methods=['GET', 'POST'])
@login_required
def telephone(id):
    from app.models import scTelephone, scContract, scAarenet, scShip
    class xEmpty(scTelephone):
        pass

    class EmptyForm(FlaskForm):
        telephone_number = StringField('telephone_number', validators=[Length(min=10, max=20)])
        sc_contract_id = SelectField('sc_contract_id', choices=[], coerce=int)
        sc_ship_id = SelectField('sc_ship_id', choices=[], coerce=int)
        sc_aarenet_id = SelectField('sc_aarenet_id', choices=[], coerce=int)
        locked = BooleanField('locked')
        submit = SubmitField('Submit')

    i_id = int(id)
    form = EmptyForm()
    o_current = xEmpty()
    
    scContracts = scContract.query.all()
    choices = [(g.id, g.code) for g in scContracts]
    choices.insert(0,(-1,'No choice'))
    form.sc_contract_id.choices = choices

    scShips = scShip.query.all()
    choices = [(g.id, g.ship_name) for g in scShips]
    choices.insert(0,(-1,'No choice'))
    form.sc_ship_id.choices = choices

    scAarenets = scAarenet.query.all()
    choices = [(g.id, g.acc_account) for g in scAarenets]
    choices.insert(0,(-1,'No choice'))
    form.sc_aarenet_id.choices = choices


    if request.method == 'POST':
        import re
        s_number = form.telephone_number.data
        s_i = re.findall('\d',str(s_number))
        s_number = ''.join(s_i)
        form.telephone_number.data = s_number
        pass
    if int(i_id) == 0:
        if form.validate_on_submit():
            if form.sc_contract_id.data ==-1:
                form.sc_contract_id.data = None
            if form.sc_aarenet_id.data ==-1:
                form.sc_aarenet_id.data = None
            if form.sc_ship_id.data ==-1:
                form.sc_ship_id.data = None
            try:
                o_new = xEmpty()
                form.populate_obj(o_new)
                db.session.add(o_new)
                db.session.commit()
                o_new.save_entityComplex()
                db.session.commit()
                id = o_new.id
                return redirect(url_for('sc.telephone', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
        return render_template('sc_telephone.html', form=form, back_url = url_for('sc.telephones'), caption = 'Seacom telephone')
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        if form.validate_on_submit():
            if form.sc_contract_id.data ==-1:
                form.sc_contract_id.data = None
            if form.sc_aarenet_id.data ==-1:
                form.sc_aarenet_id.data = None
            try:
                form.populate_obj(o_current)
                o_current.save_entityComplex()
                db.session.commit()
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        form = EmptyForm(obj=o_current)
        scContracts = scContract.query.all()
        choices = [(g.id, g.code) for g in scContracts]
        choices.insert(0,(-1,'No choice'))
        form.sc_contract_id.choices = choices

        scShips = scShip.query.all()
        choices = [(g.id, g.ship_name) for g in scShips]
        choices.insert(0,(-1,'No choice'))
        form.sc_ship_id.choices = choices

        scAarenets = scAarenet.query.all()
        choices = [(g.id, g.acc_account) for g in scAarenets]
        choices.insert(0,(-1,'No choice'))
        form.sc_aarenet_id.choices = choices
        if request.method == 'POST':
            form.telephone_number.data = s_number
            s_regex = '^[0][6][7][8][9][0]\d{4}$'
            s_i = re.findall(s_regex,s_number)
            if len(s_i) == 0:
                t_msg = 'telephone number must be 067890xxxx. Regex format is ' + s_regex
                flash(t_msg, 'danger')
    return render_template('sc_telephone.html', form=form, back_url = url_for('sc.telephones'), caption = 'Seacom telephone ' + str(id),o_current=o_current )

@sc_blueprint.route('/telephones', methods=['GET', 'POST'])
@login_required
def telephones():
    from app.models import scTelephone
    class xEmpty(scTelephone):
        pass
    from app.forms import EmptyForm
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    per_page = 25*160
    o_items = xEmpty.query.order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_telephones.html', o_items = o_items.items, caption = 'telephones List', pagination = pagination, edit_url = 'sc.telephone')

@sc_blueprint.route('/cdr/<int:id>', methods=['GET', 'POST'])
@login_required
def cdr(id):
    from app.models import scEmpty, scTelephone, scCdr
    telItem = scTelephone.query.filter_by(id=id).first()
    if telItem is None:
        resp = {
            'resp': 'No telephone'
        }
        return jsonify(resp)

    class xEmpty(scCdr):
        pass
    from app.forms import EmptyForm
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    o_items = xEmpty.query.filter_by(acc_number=telItem.telephone_number).order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_cdrs_details.html', o_items = o_items.items, caption = 'CDR List: '+ telItem.telephone_number, pagination = pagination, edit_url = 'sc.empty', o_item =telItem )
# -------------------------------------------------------------------------------
# Journey for update and list one table
# -------------------------------------------------------------------------------
@sc_blueprint.route('/journey/<int:id>', methods=['GET', 'POST'])
@login_required
def journey(id):
    from app.models import scJourney, scShip
    class xEmpty(scJourney):
        pass
    
    i_id = int(id)
    class EmptyForm(FlaskForm):
        journey_name = StringField('journey_name', validators=[Length(min=2, max=140)])
        start_date = DateField('start_date', format='%Y-%m-%d')
        end_date = DateField('end_date', format='%Y-%m-%d')
        enable = BooleanField('enable')
        sc_ship_id = SelectField('sc_ship_id', choices=[], coerce=int)
        if int(i_id) > 0:
            attachment = FileField('Attached file KML', validators=[
                FileAllowed(['kml'])
            ])
        submit = SubmitField('Submit')

    i_id = int(id)
    form = EmptyForm()
    scShips = scShip.query.all()
    form.sc_ship_id.choices = [(g.id, g.ship_name) for g in scShips]
    if int(i_id) == 0:
        if request.method == 'GET':
            from datetime import datetime
            from time import strftime, localtime
            form.start_date.data = datetime.now()
            form.end_date.data = datetime.now()
            form.enable.data = True
            form.journey_name.data = 'Seacom Journey '+datetime.now().strftime('%d-%m-%Y')
            pass
        if form.validate_on_submit():
            try:
                o_new = xEmpty()
                form.populate_obj(o_new)
                db.session.add(o_new)
                db.session.commit()
                id = o_new.id
                return redirect(url_for('sc.journey', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.journey', id=id))
        return render_template('sc_journey.html', form=form, back_url = url_for('sc.journeys'), caption = 'Seacom journey')
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        if form.validate_on_submit():
            print('Upload',request.files)
            if 'attachment' in request.files:
                # Upload KML
                files = request.files.getlist('attachment')
                print(files)
                files = [file for file in files if file.filename != '']
                for file in files:
                    print(file.filename)
                    import xml.dom.minidom as md 
                    from kml2geojson import build_feature_collection
                    # f = open(file,'rb')
                    kml = md.parseString(file.read()) 
                    get = build_feature_collection(kml)
                    if 'features' in get:
                        features = get['features']
                        places = []
                        from app.commons import geometry_type
                        for place in features:
                            params = {}
                            p_properties = place['properties']
                            key = 'properties'
                            print(place[key])
                            p_geometry = place['geometry']
                            print(p_geometry['type'])
                            if p_geometry['type'] in geometry_type:
                                from datetime import datetime
                                from time import time
                                from decimal import Decimal
                                if p_geometry['type'] == 'LineString':
                                    event_time = datetime.utcnow().timestamp()
                                    ts = time()
                                    utc_offset = (datetime.fromtimestamp(ts) - datetime.utcfromtimestamp(ts)).total_seconds()
                                    date = datetime.fromtimestamp(Decimal(event_time)+Decimal(utc_offset))
                                    yyyymmdd = date.strftime("%Y%m%d")
                                    hhmmss = date.strftime("'%H%M%S")
                                    from app.models import scPoint
                                    print (type(p_geometry['coordinates']),p_geometry['coordinates'])
                                    for item in p_geometry['coordinates']:
                                        print(item)
                                        params = {}
                                        params['longitude'] = item[0]
                                        params['latitude'] = item[1]
                                        params['sc_journey_id'] = i_id
                                        params['yyyymmdd'] = yyyymmdd
                                        params['hhmmss'] = hhmmss
                                        _scPoint = scPoint()
                                        _scPoint.longitude = params['longitude']
                                        _scPoint.latitude = params['latitude']
                                        _scPoint.sc_journey_id = params['sc_journey_id']
                                        _scPoint.yyyymmdd = params['yyyymmdd']
                                        _scPoint.hhmmss = params['hhmmss']
                                        db.session.add(_scPoint)
                                        db.session.commit()
                    pass
                # End of Upload KML
            try:
                form.populate_obj(o_current)
                db.session.commit()
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        form = EmptyForm(obj=o_current)
        form.sc_ship_id.choices = [(g.id, g.ship_name) for g in scShips]
    return render_template('sc_journey.html', form=form, back_url = url_for('sc.journeys'), caption = 'Seacom journey ' + str(id), o_current = o_current)

@sc_blueprint.route('/journeys', methods=['GET', 'POST'])
@login_required
def journeys():
    from app.models import scJourney
    class xEmpty(scJourney):
        pass
    from app.forms import EmptyForm
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    per_page = 40*160
    o_items = xEmpty.query.order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_journeys.html', o_items = o_items.items, caption = 'journey List', pagination = pagination, edit_url = 'sc.journey')

# -------------------------------------------------------------------------------
# Temlate for update and list one table
# -------------------------------------------------------------------------------
@sc_blueprint.route('/port/<int:id>', methods=['GET', 'POST'])
@login_required
def port(id):
    from app.models import scPort, scCityProvince
    class xEmpty(scPort):
        pass

    class EmptyForm(FlaskForm):
        name = StringField('name', validators=[Length(min=2, max=140)])
        address = StringField('address', validators=[Length(min=2, max=140)])
        latitude = FloatField('latitude')
        longitude = FloatField('longitude')
        type = StringField('type')
        phone_number = StringField('phone_number')
        fax_number = StringField('fax_number')
        website = StringField('website')
        email = StringField('email')
        sc_city_province_id = SelectField('sc_city_province_id', choices=[], coerce=int)
        submit = SubmitField('Submit')
    i_id = int(id)
    form = EmptyForm()
    scCityProvinces = scCityProvince.query.all()
    form.sc_city_province_id.choices = [(g.id, g.name) for g in scCityProvinces]
    if int(i_id) == 0:
        if form.validate_on_submit():
            try:
                o_new = xEmpty()
                form.populate_obj(o_new)
                db.session.add(o_new)
                db.session.commit()
                id = o_new.id
                return redirect(url_for('sc.port', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.port', id=id))
        return render_template('sc_port.html', form=form, back_url = url_for('sc.ports'), caption = 'Seacom port')
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        if form.validate_on_submit():
            try:
                form.populate_obj(o_current)
                db.session.commit()
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        form = EmptyForm(obj=o_current)
        form.sc_city_province_id.choices = [(g.id, g.name) for g in scCityProvinces]
    return render_template('sc_port.html', form=form, back_url = url_for('sc.ports'), caption = 'Seacom port ' + str(id), )

@sc_blueprint.route('/ports', methods=['GET', 'POST'])
@login_required
def ports():
    from app.models import scPort
    class xEmpty(scPort):
        pass
    from app.forms import EmptyForm
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    per_page = 40*160
    o_items = xEmpty.query.order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_ports.html', o_items = o_items.items, caption = 'Ports List', pagination = pagination, edit_url = 'sc.port')

# -------------------------------------------------------------------------------
# Member for update and list one table
# -------------------------------------------------------------------------------
@sc_blueprint.route('/member/<int:id>', methods=['GET', 'POST'])
@login_required
def member(id):
    from app.models import scMember
    class xEmpty(scMember):
        pass
    i_id = int(id)
    class EmptyForm(FlaskForm):
        username = StringField('username', validators=[Length(min=3, max=140)])
        fullname = StringField('fullname', validators=[Length(min=3, max=140)])
        email = StringField('Email address', validators = [DataRequired(), Email()])
        note = StringField('note')
        # email = StringField('email', validators=[Length(min=2, max=140)])
        if int(i_id) > 0:
            password = PasswordField('Set Password', validators=[EqualTo('confirm', message='Passwords must match')])
        else:
            password = PasswordField('New Password', validators=[DataRequired(),EqualTo('confirm', message='Passwords must match')])
        confirm = PasswordField('Repeat Password')
        confirmed = BooleanField('confirmed')
        locked = BooleanField('locked')
        ship_monitor = BooleanField('ship_monitor')
        journey_monitor = BooleanField('journey_monitor')

        submit = SubmitField('submit')
    i_id = int(id)
    form = EmptyForm()
    if int(i_id) == 0:
        if form.validate_on_submit():
            try:
                o_new = xEmpty()
                form.populate_obj(o_new)
                if(len(str(form.password.data)))>0:
                    o_new.set_password(form.password.data)
                o_new.note = ''
                db.session.add(o_new)
                db.session.commit()
                o_new.save_entityComplex()
                db.session.commit()
                id = o_new.id
                return redirect(url_for('sc.member', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.member', id=id))
        return render_template('sc_member.html', form=form, back_url = url_for('sc.members'), caption = 'Seacom member')
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        if form.validate_on_submit():
            try:
                form.populate_obj(o_current)
                if(len(str(form.password.data)))>0:
                    o_current.set_password(form.password.data)
                o_current.save_entityComplex()
                note = o_current.set_note(form.note.data)
                db.session.commit()
                o_current = xEmpty.query.filter_by(id=id).first()
                form.note.data = note
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        form = EmptyForm(obj=o_current)

    return render_template('sc_member.html', form=form, back_url = url_for('sc.members'), caption = 'Seacom member ' + str(id), )

@sc_blueprint.route('/members', methods=['GET', 'POST'])
@login_required
def members():
    from app.models import scMember
    class xEmpty(scMember):
        pass
    from app.forms import EmptyForm
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    per_page = 25*160
    o_items = xEmpty.query.order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_members.html', o_items = o_items.items, caption = 'Members List', pagination = pagination, edit_url = 'sc.member')


@sc_blueprint.route("/folium")
def folium():
    import folium
    """Simple example of a fullscreen map."""
    m = folium.Map()
    return m.get_root().render()

@sc_blueprint.route("/folium/<int:id>")
def folium_id(id):
    import folium
    from app.models import scPoint, scSOS
    id = int(id)
    sc_point = scPoint.query.filter_by(id=id).first()
    if sc_point:
        print(sc_point.sc_soss.all())
        m = folium.Map(location=[sc_point.latitude, sc_point.longitude], zoom_start=4)
        folium.Marker([sc_point.latitude, sc_point.longitude],popup='Member position').add_to(m)
        sc_sos = scSOS.query.filter_by(sc_point_id = sc_point.id).first()
        if sc_sos and sc_sos.sc_ship and sc_sos.sc_ship.mmsi is not None:
            from libs.cloudCameras.mgFiles import mgGnssRoute
            points = []
            try:
                pts = mgGnssRoute(mmsi=int(sc_sos.sc_ship.mmsi))
                for point in pts:
                    points.append(tuple([point[3]['lat'],point[3]['lon']]))
                # print(len(pts))
                # print(points)
            except:
                pass
            if len(points)>0:
                folium.PolyLine(points, color="red", weight=2.5, opacity=1).add_to(m)
                points = list(reversed(points))
                folium.Marker(points[0],popup='Lasted ship position').add_to(m)

    else:
        m = folium.Map()
    return m.get_root().render()

# -------------------------------------------------------------------------------
# Temlate for update and list one table: Contact
# -------------------------------------------------------------------------------
@sc_blueprint.route('/contact/<int:id>', methods=['GET', 'POST'])
@login_required
def contact(id):
    from app.models import scContact, scShip, scContract, scMember, scUnit
    class xEmpty(scContact):
        pass

    class EmptyForm(FlaskForm):
        fullname = StringField('fullname', validators=[Length(min=10, max=140)])
        email = StringField('email', validators=[Length(max=140)])
        phone = StringField('phone', validators=[Length(max=140)])
        address = StringField('address', validators=[Length(max=140)])
        sc_ship_id = SelectField('sc_ship_id', choices=[], coerce=int)
        sc_contract_id = SelectField('sc_contract_id', choices=[], coerce=int)
        sc_member_id = SelectField('sc_member_id', choices=[], coerce=int)
        sc_unit_id = SelectField('sc_unit_id', choices=[], coerce=int)
        submit = SubmitField('Submit')

    i_id = int(id)
    form = EmptyForm()
    o_current = xEmpty()

    scShips = scShip.query.all()
    choices = [(g.id, g.ship_name) for g in scShips]
    choices.insert(0,(-1,'No choice'))
    form.sc_ship_id.choices = choices

    scContracts = scContract.query.all()
    choices = [(g.id, g.code) for g in scContracts]
    choices.insert(0,(-1,'No choice'))
    form.sc_contract_id.choices = choices

    scMembers = scMember.query.all()
    choices = [(g.id, g.fullname) for g in scMembers]
    choices.insert(0,(-1,'No choice'))
    form.sc_member_id.choices = choices

    scUnits = scUnit.query.all()
    choices = [(g.id, g.name) for g in scUnits]
    choices.insert(0,(-1,'No choice'))
    form.sc_unit_id.choices = choices

    if int(i_id) == 0:
        if 'unit_id' in request.values:
            form.sc_unit_id.data = int(request.values['unit_id'])
            
        if form.validate_on_submit():
            if form.sc_contract_id.data == -1:
                form.sc_contract_id.data = None
            if form.sc_ship_id.data == -1:
                form.sc_ship_id.data = None
            if form.sc_member_id.data == -1:
                form.sc_member_id.data = None
            if form.sc_unit_id.data == -1:
                form.sc_unit_id.data = None
            try:
                o_new = xEmpty()
                form.populate_obj(o_new)
                db.session.add(o_new)
                db.session.commit()
                o_new.save_entityComplex()
                db.session.commit()
                id = o_new.id
                return redirect(url_for('sc.contact', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.contact', id=id))
        return render_template('sc_contact.html', form=form, back_url = url_for('sc.contacts'), caption = 'Seacom Contact', o_current = None)
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        if form.validate_on_submit():
            if form.sc_contract_id.data == -1:
                form.sc_contract_id.data = None
            if form.sc_ship_id.data == -1:
                form.sc_ship_id.data = None
            if form.sc_member_id.data == -1:
                form.sc_member_id.data = None
            if form.sc_unit_id.data == -1:
                form.sc_unit_id.data = None

            try:
                form.populate_obj(o_current)
                o_current.save_entityComplex()
                db.session.commit()
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        form = EmptyForm(obj=o_current)
        scShips = scShip.query.all()
        choices = [(g.id, g.ship_name) for g in scShips]
        choices.insert(0,(-1,'No choice'))
        form.sc_ship_id.choices = choices

        scContracts = scContract.query.all()
        choices = [(g.id, g.code) for g in scContracts]
        choices.insert(0,(-1,'No choice'))
        form.sc_contract_id.choices = choices

        scMembers = scMember.query.all()
        choices = [(g.id, g.fullname) for g in scMembers]
        choices.insert(0,(-1,'No choice'))
        form.sc_member_id.choices = choices

        scUnits = scUnit.query.all()
        choices = [(g.id, g.name) for g in scUnits]
        choices.insert(0,(-1,'No choice'))
        form.sc_unit_id.choices = choices

    return render_template('sc_contact.html', form=form, back_url = url_for('sc.contacts'), caption = 'Seacom Contact ' + str(id), o_current = o_current)

@sc_blueprint.route('/contacts', methods=['GET', 'POST'])
@login_required
def contacts():
    from app.models import scContact
    class xEmpty(scContact):
        pass
    from app.forms import EmptyForm
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    o_items = xEmpty.query.order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_contacts.html', o_items = o_items.items, caption = 'Contacts List', pagination = pagination, edit_url = 'sc.contact')

# -------------------------------------------------------------------------------
# End of Temlate for update and list one table: Contact
# -------------------------------------------------------------------------------

# -------------------------------------------------------------------------------
# Temlate for update and list one table: Photo
# -------------------------------------------------------------------------------
@sc_blueprint.route('/photo/<int:id>', methods=['GET', 'POST'])
@login_required
def photo(id):
    # return redirect(url_for('sc.photos'))
    from app.models import scPhoto, scMember, scJourney
    # from app.api_urls import ALLOWED_EXTENSIONS as ALLOWED_EXTENSIONS3
    # from app.commons import ALLOWED_EXTENSIONS
    ALLOWED_EXTENSIONS3 = ['png', 'jpg', 'jpeg']
    class xEmpty(scPhoto):
        pass
    class EmptyForm(FlaskForm):
        caption = StringField('caption', validators=[Length(min=2, max=50)])
        sc_member_id = SelectField('sc_member_id', choices=[], coerce=int)
        sc_journey_id = SelectField('sc_journey_id', choices=[], coerce=int)
        attachment = FileField('Attached file KML', validators=[
                FileAllowed(ALLOWED_EXTENSIONS3)
            ])
        submit = SubmitField('Submit')
    i_id = int(id)
    form = EmptyForm()
    scMembers = scMember.query.all()
    choices = [(g.id, g.fullname) for g in scMembers]
    choices.insert(0,(-1,'No choice'))
    form.sc_member_id.choices = choices

    scJourneys = scJourney.query.all()
    choices = [(g.id, g.journey_name) for g in scJourneys]
    choices.insert(0,(-1,'No choice'))
    form.sc_journey_id.choices = choices
    if int(i_id) == 0:
        if form.validate_on_submit():
            if form.sc_member_id.data == -1:
                form.sc_member_id.data = None
            if form.sc_journey_id.data == -1:
                form.sc_journey_id.data = None
            try:
                o_new = xEmpty()
                form.populate_obj(o_new)
                db.session.add(o_new)
                db.session.commit()
                id = o_new.id
                if 'attachment' in request.files:
                    # Upload KML
                    files = request.files.getlist('attachment')
                    print(files)
                    files = [file for file in files if file.filename != '']
                    for file in files:
                        print(file.filename)
                        try:
                            scPhoto.save_image(id, file)
                            t_msg = 'Upload Success' 
                            flash(t_msg)
                        except Exception as ex:
                            # db.session.rollback()
                            app.logger.info(ex, 'error add a attachment')
                            t_msg = 'Upload file fail' 
                            flash(t_msg)
                return redirect(url_for('sc.photo', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.photo', id=id))
        return render_template('sc_photo.html', form=form, back_url = url_for('sc.photos'), caption = 'Seacom photo')
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        if form.validate_on_submit():
            if form.sc_member_id.data == -1:
                form.sc_member_id.data = None
            if form.sc_journey_id.data == -1:
                form.sc_journey_id.data = None
            try:
                form.populate_obj(o_current)
                db.session.commit()
                t_msg = 'Success' 
                flash(t_msg)
                if 'attachment' in request.files:
                    # Upload KML
                    files = request.files.getlist('attachment')
                    print(files)
                    files = [file for file in files if file.filename != '']
                    for file in files:
                        print(file.filename)
                        try:
                            scPhoto.save_image(id, file)
                            t_msg = 'Upload Success' 
                            flash(t_msg)
                        except Exception as ex:
                            # db.session.rollback()
                            app.logger.info(ex, 'error add a attachment')
                            t_msg = 'Upload file fail' 
                            flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        form = EmptyForm(obj=o_current)
        scMembers = scMember.query.all()
        choices = [(g.id, g.fullname) for g in scMembers]
        choices.insert(0,(-1,'No choice'))
        form.sc_member_id.choices = choices

        scJourneys = scJourney.query.all()
        choices = [(g.id, g.journey_name) for g in scJourneys]
        choices.insert(0,(-1,'No choice'))
        form.sc_journey_id.choices = choices
        print(o_current.get_image_path())

    return render_template('sc_photo.html', form=form, back_url = url_for('sc.photos'), caption = 'Seacom photo ' + str(id), o_current = o_current)

@sc_blueprint.route('/photos', methods=['GET', 'POST'])
@login_required
def photos():
    from app.models import scPhoto
    class xEmpty(scPhoto):
        pass
    from app.forms import EmptyForm
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    o_items = xEmpty.query.order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_photos.html', o_items = o_items.items, caption = 'photos List', pagination = pagination, edit_url = 'sc.photo')

# -------------------------------------------------------------------------------
# End of Temlate for update and list one table: Photo
# -------------------------------------------------------------------------------

# -------------------------------------------------------------------------------
# Temlate for update and list one table: SOS
# -------------------------------------------------------------------------------
@sc_blueprint.route('/sos/<int:id>', methods=['GET', 'POST'])
@login_required
def sos(id):
    from app.models import scEmpty, scSOS, scShip, scMember
    class xEmpty(scSOS):
        pass

    class EmptyForm(FlaskForm):
        caption = StringField('caption', validators=[Length(min=2, max=140)])
        sc_ship_id = SelectField('sc_ship_id', choices=[], coerce=int)
        sc_member_id = SelectField('sc_member_id', choices=[], coerce=int)
        enable = BooleanField('enable')
        # sc_ship_id
        submit = SubmitField('Submit')
    i_id = int(id)
    form = EmptyForm()
    scShips = scShip.query.all()
    choices = [(g.id, g.ship_name) for g in scShips]
    choices.insert(0,(-1,'No choice'))
    form.sc_ship_id.choices = choices

    scMembers = scMember.query.all()
    choices = [(g.id, g.fullname) for g in scMembers]
    choices.insert(0,(-1,'No choice'))
    form.sc_member_id.choices = choices

    if int(i_id) == 0:
        if form.validate_on_submit():
            if form.sc_ship_id.data == -1:
                form.sc_ship_id.data = None
            if form.sc_member_id.data == -1:
                form.sc_member_id.data = None
            try:
                o_new = xEmpty()
                form.populate_obj(o_new)
                db.session.add(o_new)
                db.session.commit()
                id = o_new.id
                o_new.UpdateNotify()
                return redirect(url_for('sc.sos', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.sos', id=id))
        return render_template('sc_sos.html', form=form, back_url = url_for('sc.soss'), caption = 'Seacom sos')
    if int(i_id) != 0:
        print('------------------ UpdateNotify')
        o_current = xEmpty.query.filter_by(id=id).first()
        if form.validate_on_submit():
            if form.sc_ship_id.data == -1:
                form.sc_ship_id.data = None
            if form.sc_member_id.data == -1:
                form.sc_member_id.data = None
            try:
                form.populate_obj(o_current)
                db.session.commit()
                print('------------------ UpdateNotify')
                o_current.UpdateNotify()
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        form = EmptyForm(obj=o_current)
        scShips = scShip.query.all()
        choices = [(g.id, g.ship_name) for g in scShips]
        choices.insert(0,(-1,'No choice'))
        form.sc_ship_id.choices = choices

        scMembers = scMember.query.all()
        choices = [(g.id, g.fullname) for g in scMembers]
        choices.insert(0,(-1,'No choice'))
        form.sc_member_id.choices = choices
    return render_template('sc_sos.html', form=form, back_url = url_for('sc.soss'), caption = 'Seacom sos ' + str(id), )

@sc_blueprint.route('/soss', methods=['GET', 'POST'])
@login_required
def soss():
    from app.models import scEmpty, scSOS
    class xEmpty(scSOS):
        pass
    from app.forms import EmptyForm
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    o_items = xEmpty.query.order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_soss.html', o_items = o_items.items, caption = 'sos List', pagination = pagination, edit_url = 'sc.sos')

# -------------------------------------------------------------------------------
# END OF Temlate for update and list one table: SOS
# -------------------------------------------------------------------------------

# -------------------------------------------------------------------------------
# Temlate for update and list one table: Contract
# -------------------------------------------------------------------------------
@sc_blueprint.route('/contract/<int:id>', methods=['GET', 'POST'])
@login_required
def contract(id):
    ALLOWED_EXTENSIONS = ['pdf', 'doc', 'docx']
    from app.models import scContract, scShipOwner
    class xEmpty(scContract):
        pass

    i_id = int(id)
    class EmptyForm(FlaskForm):
        code = StringField('code', validators=[Length(min=2, max=140)])
        sc_shipowner_id = SelectField('sc_shipowner_id', choices=[], coerce=int)
        if int(i_id) > 0:
            attachment = FileField('Attached file (pdf, doc, docx)', validators=[
                    FileAllowed(ALLOWED_EXTENSIONS)
                ])
        submit = SubmitField('Submit')
    form = EmptyForm()

    scShipOwners = scShipOwner.query.all()
    choices = [(g.id, g.full_name) for g in scShipOwners]
    form.sc_shipowner_id.choices = choices

    if int(i_id) == 0:
        if form.validate_on_submit():
            try:
                o_new = xEmpty()
                form.populate_obj(o_new)
                db.session.add(o_new)
                db.session.commit()
                o_new.save_entityComplex()
                db.session.commit()
                id = o_new.id
                return redirect(url_for('sc.contract', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.contract', id=id))
        return render_template('sc_contract.html', form=form, back_url = url_for('sc.contracts'), caption = 'Seacom contract')
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        data = request.values
        if "attachment_id" in data:
            from app.models import scAttachment
            attachment_id = int(data["attachment_id"])
            _attachement = scAttachment.query.filter_by(id = attachment_id).first()
            if _attachement:
                if _attachement.sc_contract_id == o_current.id:
                    _attachement.delete_attachment(attachment_id = attachment_id)
            return redirect(url_for('sc.contract', id=id))
            pass
        if form.validate_on_submit():
            try:
                form.populate_obj(o_current)
                o_current.save_entityComplex()
                db.session.commit()
                t_msg = 'Success' 
                flash(t_msg)
                if 'attachment' in request.files:
                    from app.models import scAttachment
                    files = request.files.getlist('attachment')
                    print(files)
                    files = [file for file in files if file.filename != '']
                    for file in files:
                        print(file.filename)
                        try:
                            xAttachment = scAttachment()
                            xAttachment.name = file.filename
                            xAttachment.sc_contract_id = int(i_id)
                            db.session.add(xAttachment)
                            db.session.commit()
                            id = xAttachment.id
                            scAttachment.save_attachment(id,file )
                            t_msg = 'Upload Success' 
                            flash(t_msg)
                        except Exception as ex:
                            # db.session.rollback()
                            app.logger.info(ex, 'error add a attachment')
                            t_msg = 'Upload file fail' 
                            flash(t_msg)
                
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        form = EmptyForm(obj=o_current)
        scShipOwners = scShipOwner.query.all()
        choices = [(g.id, g.full_name) for g in scShipOwners]
        form.sc_shipowner_id.choices = choices
    return render_template('sc_contract.html', form=form, back_url = url_for('sc.contracts'), caption = 'Seacom contract ' + str(id), o_current = o_current)

@sc_blueprint.route('/contracts', methods=['GET', 'POST'])
@login_required
def contracts():
    from app.models import scContract
    class xEmpty(scContract):
        pass
    from app.forms import EmptyForm
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    per_page = 25*160
    o_items = xEmpty.query.order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_contracts.html', o_items = o_items.items, caption = 'Contracts Management', pagination = pagination, edit_url = 'sc.contract')

# -------------------------------------------------------------------------------
# End of Contract Temlate for update and list one table: Contract
# -------------------------------------------------------------------------------

# scIcon
@sc_blueprint.route('/icons', methods=['GET', 'POST'])
@login_required
def icons():
    from app.models import scIcon
    page = request.args.get('page', 1, type=int)
    class IconForm(FlaskForm):
        icon_name = StringField("Tên (chứa cả tên mở rộng)", validators=[Length(min=2, max=20, message="Giá trị chứa 2 đến 20 ký tự")])
        file = FileField('Icon', validators=[FileAllowed(['png'], 'icon đuôi mở rộng là .png.')])
        add = SubmitField('Thêm')
        update = SubmitField('Cập nhật')
    form = IconForm()
    if form.validate_on_submit():
        if form.add.data:
            print('add')
            new_icon = scIcon(name=form.icon_name.data)
            try:
                db.session.add(new_icon)
                db.session.commit()
            except Exception as ex:
                app.logger.info(ex, "error add a new icon")
                flash("Thêm thất bại")
            flash("Thêm thành công")
            return redirect(url_for('icons', page=page))
        if form.update.data:
            print('update')
            return redirect(url_for('icons', page=page))
    per_page = app.config['ITEMS_PER_PAGE']
    sc_icons = scIcon.query.paginate(page, per_page, False)
    total = sc_icons.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    fields = [{"name": "Mã", "attr": "id"},
              {"name": "Tên", "attr": "name"}, ]
    return render_template('icons.html', items=sc_icons.items, pagination=pagination, form=form, fields=fields)

# ----------------------------------------------------- Location and topic
_url_sc_openstreetmap = 'https://tile.openstreetmap.org/'
# _url_sc_arcgisonline = 'https://server.arcgisonline.com/ArcGIS/rest/services/Ocean_Basemap/MapServer/tile/'
import urllib.parse
_urls = urllib.parse.urlsplit(_url_sc_openstreetmap)
url_sc_openstreetmap = _urls.scheme+'://'+_urls.netloc

_sc_str_latlg = """
        <script src="{{leafletjs}}"></script>
        <script>
    var OpenStreetMap = L.tileLayer('"""+url_sc_openstreetmap+"""/{z}/{x}/{y}.png', {attribution: '&copy; oMap teams'});
	var map = L.map('map', {
		center: [16.7806659,108.9448516],
		zoom: 5,
		layers: [OpenStreetMap]
	});
	var baseLayers = {
		"OpenStreetMap": OpenStreetMap
	};
	L.control.layers(baseLayers).addTo(map);

    var popup = L.popup();
    var marker_latlg = null;
    var latlg = document.getElementById('latlg');
    if (latlg.value !="" && marker_latlg == null ){
        var coord = latlg.value.split(',');
        var lat = coord[0].split('(');
        console.log(lat);
        var lng = coord[1].split(')');
        console.log(lng);
        marker_latlg = L.marker([parseFloat(lat[0]), parseFloat(lng[0])], {title: "AIS LRIT", draggable: true}).addTo(map).bindPopup("From").on('dragend', function() {
            var lt1 = String(marker_latlg.getLatLng().lat.toFixed(8));
            var lg1 = String(marker_latlg.getLatLng().lng.toFixed(8));
            latlg.value =lt1+","+lg1;
            var coord = String(marker_latlg.getLatLng()).split(',');
            console.log(coord);
            var lat = coord[0].split('(');
            console.log(lat);
            var lng = coord[1].split(')');
            console.log(lng);
            marker_latlg.bindPopup("<b>seacom CloudCamera</b><br />AIS LRIT <br />Moved to: " + lat[1] + ", " + lng[0] + ".");
        });
    }
    
    function onMapClick(e) {
        
        var lt = String(e.latlng.lat.toFixed(8));
        var lg = String(e.latlng.lng.toFixed(8));
        
        
        if( marker_latlg == null ) {
            if (latlg.value ==""){
                latlg.value =lt+","+lg;
            }
            marker_latlg = L.marker(e.latlng, {draggable: true}).addTo(map).bindPopup("<b>seacom CloudCamera</b><br />From <br /> at "+e.latlng.toString()).openPopup().on('dragend', function() {
                var lt1 = String(marker_latlg.getLatLng().lat.toFixed(8));
                var lg1 = String(marker_latlg.getLatLng().lng.toFixed(8));
                latlg.value =lt1+","+lg1;
			    var coord = String(marker_latlg.getLatLng()).split(',');
			    console.log(coord);
			    var lat = coord[0].split('(');
			    console.log(lat);
			    var lng = coord[1].split(')');
			    console.log(lng);
			    marker_latlg.bindPopup("<b>seacom CloudCamera</b><br />AIS LIT <br />Moved to: " + lat[1] + ", " + lng[0] + ".");
		    });
        }

	}

    map.on('click', onMapClick);
        {{sc_js }}
            

        </script>
    """
# -------------------------------------------------------------------------------
# Temlate for update and list one table: location
# -------------------------------------------------------------------------------
@sc_blueprint.route('/location', defaults={'id': 0}, methods=['GET', 'POST'])
@sc_blueprint.route('/location/<int:id>', methods=['GET', 'POST'])
@login_required
def location(id):
    _template = Template(_sc_str_latlg)
    leafletjs = url_for('static', filename='leaflet/leaflet.js')
    sc_js = ''
    sc_scripts = _template.render(leafletjs = leafletjs, sc_js= sc_js)
    from app import app, db
    from app.models import scLocation, scIcon
    class EmptyForm(FlaskForm):
        name = StringField('name',validators=[Length(min=5, max=140)])
        latlg = StringField('latlg')
        address = StringField('address')
        phone = StringField('phone')
        website = StringField('website')
        email = StringField('email')
        scIconID = SelectField('scIconID', choices=[], coerce=int)
        actors = StringField('actors')
        
        submit = SubmitField('Submit')
    i_id = int(id)
    form = EmptyForm()
    form.scIconID.choices = [(icon.id, icon.name) for icon in scIcon.query.all()]
    if int(i_id) == 0:
        if form.validate_on_submit():
            try:
                o_new = scLocation()
                form.populate_obj(o_new)
                db.session.add(o_new)
                db.session.flush()
                db.session.commit()
                id = o_new.id
                return redirect(url_for('sc.location', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.locations', id=id))
        return render_template('location.html', form=form, back_url = url_for('sc.locations'), caption = 'App Empty', sc_scripts = sc_scripts)
    if int(i_id) != 0:
        o_current = scLocation.query.filter_by(id=id).first()
        if form.validate_on_submit():
            try:
                form.populate_obj(o_current)
                db.session.commit()
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = scLocation.query.filter_by(id=id).first()
                pass
        form = EmptyForm(obj=o_current)
        form.scIconID.choices = [(icon.id, icon.name) for icon in scIcon.query.all()]
    _template = Template(_sc_str_latlg)
    leafletjs = url_for('static', filename='leaflet/leaflet.js')
    locations = [o_current]
    if (len(locations))>0:
        sc_js += 'var locs = {}; \n '
        for item in locations:
            str_Popop = '<b><a href = "{}">seacomCam</a></b><br>'.format(url_for('sc.location', id=item.id))
            str_Popop += '<small><b>name:</b> {}</small><br>'.format(item.name)
            str_Popop += '<small><b>address:</b> {}</small><br>'.format(item.address)
            str_Popop += '<small><b>tel:</b> {}</small><br>'.format(item.phone)
            if item.scTopic:
                str_Popop += '<small><b>Topic:</b> <a href = "{}">{}</a></small><br>'.format(url_for('sc.topic', id=item.scTopic.id), item.scTopic.name)
            sc_js += 'marker_latlg.bindPopup(\''+str_Popop+'\');'
    sc_scripts = _template.render(leafletjs = leafletjs, sc_js= sc_js)
    return render_template('location.html', form=form, back_url = url_for('sc.locations'), caption = 'seacomCam locations ' + str(id), sc_scripts= sc_scripts)

@sc_blueprint.route('/locations', methods=['GET', 'POST'])
@login_required
def locations():
    caption = 'seacomCam locations List '
    from auth import app, db
    from flask_paginate import Pagination, get_page_args
    from app.models import scLocation
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    per_page = 25*160
    o_items = scLocation.query.order_by(scLocation.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    form = FlaskForm()
    _template = Template(_sc_str_latlg_topic)
    leafletjs = url_for('static', filename='leaflet/leaflet.js')
    sc_js = ''
    locations = o_items.items
    if (len(locations))>0:
        sc_js += 'var locs = {}; \n '
        for item in locations:
            latlg = str(item.latlg)
            latitude = float(latlg.split(',')[0])
            longitude = float(latlg.split(',')[1])
            if item.sc_icon is not None:
                pass
                icon = ""
                icon += ";\n"
                icon += "var greenIcon = L.icon({"
                icon += 'iconUrl: "{}",'.format(item.sc_icon.get_icon_url())
                icon += "iconSize:     [64, 64],"
                # icon += "shadowSize:   [32, 32],"
                # icon += "iconAnchor:   [22, 22],"
                # icon += "shadowAnchor: [4, 62],"
                icon += "popupAnchor:  [0, -64]"
                icon += "});  \n "
                sc_js += icon
                sc_js += 'locs['+str(item.id)+'] = L.marker([parseFloat('+str(latitude)+'), parseFloat('+str(longitude)+')], {icon: greenIcon}, {title: "MAP location"}).addTo(map); \n '  
            else:
                sc_js += 'locs['+str(item.id)+'] = L.marker([parseFloat('+str(latitude)+'), parseFloat('+str(longitude)+')], {title: "MAP location"}).addTo(map); \n '  
            pass
            str_Popop = '<b><a href = "{}">seacomCam</a></b><br>'.format(url_for('sc.location', id=item.id))
            str_Popop += '<small><b>name:</b> {}</small><br>'.format(item.name)
            str_Popop += '<small><b>address:</b> {}</small><br>'.format(item.address)
            str_Popop += '<small><b>tel:</b> {}</small><br>'.format(item.phone)
            if item.scTopic:
                str_Popop += '<small><b>Topic:</b> <a href = "{}">{}</a></small><br>'.format(url_for('sc.topic', id=item.scTopic.id), item.scTopic.name)
            sc_js += 'locs['+str(item.id)+'].bindPopup(\''+str_Popop+'\');'
            sc_js += 'locs['+str(item.id)+'].setOpacity(0.9);'
    sc_scripts = _template.render(leafletjs = leafletjs, sc_js= sc_js)

    return render_template('locations.html', o_items = o_items.items, caption = caption, pagination = pagination, edit_url = 'sc.location', form = form, sc_scripts = sc_scripts)

# end of seacom location

_sc_str_latlg_topic = """
        <script src="{{leafletjs}}"></script>
        <script>
    var OpenStreetMap = L.tileLayer('"""+url_sc_openstreetmap+"""/{z}/{x}/{y}.png', {attribution: '&copy; oMap teams'});
	var map = L.map('map', {
		center: [16.7806659,108.9448516],
		zoom: 5,
		layers: [OpenStreetMap]
	});
	var baseLayers = {
		"OpenStreetMap": OpenStreetMap
	};
	L.control.layers(baseLayers).addTo(map);

    var popup = L.popup();
    var marker_latlg = null;
    var latlg = document.getElementById('latlg');
    if (latlg.value !="" && marker_latlg == null ){
        var coord = latlg.value.split(',');
        var lat = coord[0].split('(');
        console.log(lat);
        var lng = coord[1].split(')');
        console.log(lng);
        marker_latlg = L.marker([parseFloat(lat[0]), parseFloat(lng[0])], {title: "by TOPIC", draggable: true}).addTo(map).bindPopup("From").on('dragend', function() {
            var lt1 = String(marker_latlg.getLatLng().lat.toFixed(8));
            var lg1 = String(marker_latlg.getLatLng().lng.toFixed(8));
            latlg.value =lt1+","+lg1;
            var coord = String(marker_latlg.getLatLng()).split(',');
            console.log(coord);
            var lat = coord[0].split('(');
            console.log(lat);
            var lng = coord[1].split(')');
            console.log(lng);
            marker_latlg.bindPopup("<b>seacom CloudCamera</b><br />by TOPIC <br />Moved to: " + lat[1] + ", " + lng[0] + ".");
        });
    }
    
    function onMapClick(e) {
        
        var lt = String(e.latlng.lat.toFixed(8));
        var lg = String(e.latlng.lng.toFixed(8));
        
        
        if( marker_latlg == null ) {
            if (latlg.value ==""){
                latlg.value =lt+","+lg;
            }
            marker_latlg = L.marker(e.latlng, {draggable: true}).addTo(map).bindPopup("<b>seacom CloudCamera</b><br />From <br /> at "+e.latlng.toString()).openPopup().on('dragend', function() {
                var lt1 = String(marker_latlg.getLatLng().lat.toFixed(8));
                var lg1 = String(marker_latlg.getLatLng().lng.toFixed(8));
                latlg.value =lt1+","+lg1;
			    var coord = String(marker_latlg.getLatLng()).split(',');
			    console.log(coord);
			    var lat = coord[0].split('(');
			    console.log(lat);
			    var lng = coord[1].split(')');
			    console.log(lng);
			    marker_latlg.bindPopup("<b>seacom CloudCamera</b><br />by TOPIC <br />Moved to: " + lat[1] + ", " + lng[0] + ".");
		    });
        }

	}
    map.on('click', onMapClick);
        {{sc_js }}

        </script>
    """
from jinja2 import Template
# -------------------------------------------------------------------------------
# Temlate for update and list one table: dossiers
# -------------------------------------------------------------------------------
@sc_blueprint.route('/topic/<int:id>', methods=['GET', 'POST'])
@login_required
def topic(id):
    caption = 'Dossier/Records '
    o_current = None
    _template = Template(_sc_str_latlg_topic)
    leafletjs = url_for('static', filename='leaflet/leaflet.js')
    sc_js = ''
    sc_scripts = _template.render(leafletjs = leafletjs, sc_js= sc_js)
    i_id = int(id)

    from app import app, db
    from wtforms.widgets import TextArea
    from app.models import scTopic, scLocation, scIcon, scPhoto, scAttachment, scDomain, scComment
    if i_id>0:
        topic = scTopic.query.filter_by(id=i_id).first()
        if not topic:
            return render_template('200error.html'), 200
    class EmptyForm(FlaskForm):
        name = StringField('name', validators=[Length(min=2, max=140)])
        scTopicTpyeID = SelectField('Dossier Type', choices=[], coerce=int, validate_choice=False)
        status = SelectField('status', choices=[], coerce=int)
        note = StringField('equipments ID list')
        
        start_date = DateField("start_date")
        end_date = DateField("end_date")
        diary_status = SelectField('diary_status', choices=[], coerce=int, validate_choice=False)

        submit = SubmitField('Submit')

    form = EmptyForm()
    form = scTopic().update_choices(form)
    form.status.choices = [(item[0], item[1]) for item in scDomain.get_domains('topic_status')]
    form.diary_status.choices = [(item[0], item[1]) for item in scDomain.get_domains('task_status')]

    if int(i_id) == 0:
        if form.validate_on_submit():
            try:
                o_new = scTopic()
                form =  scTopic().set_choices(form)
                form.populate_obj(o_new)
                o_new.user_id = current_user.id
                o_new.note = ''
                db.session.add(o_new)
                db.session.flush()
                db.session.commit()
                id = o_new.id
                return redirect(url_for('sc.topic', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.topics', id=id))
        return render_template('topic.html', form=form, back_url = url_for('sc.topics'), caption = caption, id=id, sc_scripts = sc_scripts, o_current = o_current)
    if int(i_id) != 0:
        o_current = scTopic.query.filter_by(id=id).first()
        data = request.values
        if "attachment_id" in data:
            from app.models import scAttachment
            attachment_id = int(data["attachment_id"])
            _attachement = scAttachment.query.filter_by(id = attachment_id).first()
            if _attachement:
                if _attachement.scTopicID == o_current.id:
                    _attachement.delete_attachment(attachment_id = attachment_id)
            return redirect(url_for('sc.topic', id=id))
        if "image_id" in data:
            from app.models import scPhoto
            image_id = int(data["image_id"])
            _image = scPhoto.query.filter_by(id = image_id).first()
            if _image:
                if _image.scTopicID == o_current.id:
                    _image.delete_image(image_id = image_id)
            return redirect(url_for('sc.topic', id=id))
        if form.validate_on_submit() and 'sm_location' not in request.values and 'sm_img' not in request.values and 'sm_file' not in request.values and 'sm_comment' not in request.values and 'sm_comment_edit' not in request.values:
            try:
                form =  scTopic().set_choices(form)
                form.populate_obj(o_current)
                note = o_current.set_note(form.note.data)
                db.session.commit()
                form.note.data = note
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
        else:
            if request.method == 'POST':
                if 'sm_location' in request.values:
                    latlg = request.values.get('latlg', None)
                    if latlg is not None and latlg!='':
                        loc_new = scLocation()
                        loc_new.scTopicID = id
                        loc_new.name = request.values.get('name', '')
                        loc_new.address = request.values.get('address', '')
                        loc_new.phone = request.values.get('phone', '')
                        loc_new.website = request.values.get('website', '')
                        loc_new.email = request.values.get('email', '')
                        loc_new.scIconID = request.values.get('icon', 1)
                        loc_new.latlg = latlg
                        try:
                            db.session.add(loc_new)
                            db.session.flush()
                            db.session.commit()
                            loc_new.save()
                            flash('add location id = {}'.format(loc_new.id))
                        except Exception as e:
                            db.session.rollback()
                            t_msg = ''
                            if hasattr(e, 'message'):
                                t_msg = e.message
                            else:
                                t_msg = str(e)
                            flash(t_msg)
                    else:
                        flash('insert location failure', 'danger')    
                elif 'sm_img' in request.values:
                    if 'images_upload' in request.files:
                        files = request.files.getlist('images_upload')
                        files = [file for file in files if file.filename != '']
                        for _file in files:
                            photo_new = scPhoto()
                            photo_new.scTopicID = id
                            try:
                                db.session.add(photo_new)
                                db.session.flush()
                                db.session.commit()
                                photo_id = photo_new.id
                                # photo_new.save(file=_file)
                                scPhoto.save_image(photo_id, _file)
                                flash('add file/image id = {}'.format(photo_new.id))
                            except Exception as e:
                                db.session.rollback()
                                t_msg = ''
                                if hasattr(e, 'message'):
                                    t_msg = e.message
                                else:
                                    t_msg = str(e)
                                flash(t_msg)
                elif 'sm_file' in request.values:
                    if 'files_upload' in request.files:
                        files = request.files.getlist('files_upload')
                        files = [file for file in files if file.filename != '']
                        for _file in files:
                            attachment_new = scAttachment()
                            attachment_new.scTopicID = id
                            attachment_new.name = _file.filename
                            try:
                                db.session.add(attachment_new)
                                db.session.flush()
                                db.session.commit()
                                # attachment_new.save(file=_file)
                                a_id = attachment_new.id
                                scAttachment.save_attachment(a_id,_file )
                                flash('add file/image id = {}'.format(attachment_new.id))
                            except Exception as e:
                                db.session.rollback()
                                t_msg = ''
                                if hasattr(e, 'message'):
                                    t_msg = e.message
                                else:
                                    t_msg = str(e)
                                flash(t_msg)
                elif 'sm_comment' in request.values:
                    cmt_new = scComment()
                    form.populate_obj(cmt_new)
                    cmt_new.scTopicID = id
                    cmt_new.title = request.values.get('title', '')
                    cmt_new.content = request.values.get('content', '')

                    cmt_new.UserID = current_user.id
                    try:
                        db.session.add(cmt_new)
                        db.session.flush()
                        db.session.commit()
                        cmt_new.save_entityComplex()
                        db.session.commit()
                        flash('add scComment id = {}'.format(cmt_new.id))
                    except Exception as e:
                        db.session.rollback()
                        t_msg = ''
                        if hasattr(e, 'message'):
                            t_msg = e.message
                        else:
                            t_msg = str(e)
                        flash(t_msg)
                
                    pass
                elif 'sm_comment_edit' in request.values:
                    commentid = int(request.values.get('commentid', ''))
                    cmt_old = scComment.query.filter(scComment.id==commentid).first()
                    if cmt_old:
                        form.populate_obj(cmt_old)
                        cmt_old.title = request.values.get('title', '')
                        cmt_old.content = request.values.get('content', '')
                        cmt_old.save_entityComplex()
                        try:
                            db.session.commit()
                            flash('update scComment id = {}'.format(cmt_old.id))
                        except Exception as e:
                            db.session.rollback()
                            t_msg = ''
                            if hasattr(e, 'message'):
                                t_msg = e.message
                            else:
                                t_msg = str(e)
                            flash(t_msg)
                else:
                    t_msg = form.errors 
                    flash(str(t_msg), 'danger')
                    o_current = scTopic.query.filter_by(id=id).first()
                    pass
        form = EmptyForm(obj=o_current)
        form = scTopic().update_choices(form)
        form.status.choices = [(item[0], item[1]) for item in scDomain.get_domains('topic_status')]
        form.diary_status.choices = [(item[0], item[1]) for item in scDomain.get_domains('task_status')]
    o_current = scTopic.query.filter_by(id=id).first()
    # end of update cim
    _template = Template(_sc_str_latlg_topic)
    leafletjs = url_for('static', filename='leaflet/leaflet.js')
    sc_js = ''
    locations = o_current.scLocations.all()
    if (len(locations))>0:
        sc_js += 'var locs = {}; \n '
        for item in locations:
            latlg = str(item.latlg)
            latitude = float(latlg.split(',')[0])
            longitude = float(latlg.split(',')[1])
            if item.scIconID is not None:
                pass
                icon = ""
                icon += ";\n"
                icon += "var greenIcon = L.icon({"
                icon += 'iconUrl: "{}",'.format(item.sc_icon.get_icon_url())
                icon += "iconSize:     [64, 64],"
                # icon += "shadowSize:   [32, 32],"
                # icon += "iconAnchor:   [22, 22],"
                # icon += "shadowAnchor: [4, 62],"
                icon += "popupAnchor:  [0, -16]"
                icon += "});"
                sc_js += icon
                sc_js += 'locs['+str(item.id)+'] = L.marker([parseFloat('+str(latitude)+'), parseFloat('+str(longitude)+')], {icon: greenIcon}, {title: "MAP location"}).addTo(map); \n '  
            else:
                sc_js += 'locs['+str(item.id)+'] = L.marker([parseFloat('+str(latitude)+'), parseFloat('+str(longitude)+')], {title: "MAP location"}).addTo(map); \n '  
            pass
            str_Popop = '<b><a href = "{}">seacomCam</a></b><br>'.format(url_for('sc.location', id=item.id))
            str_Popop += '<small><b>name:</b> {}</small><br>'.format(item.name)
            str_Popop += '<small><b>address:</b> {}</small><br>'.format(item.address)
            str_Popop += '<small><b>tel:</b> {}</small><br>'.format(item.phone)
            if item.scTopic:
                str_Popop += '<small><b>Topic:</b> <a href = "{}">{}</a></small><br>'.format(url_for('sc.topic', id=item.scTopic.id), item.scTopic.name)
            sc_js += 'locs['+str(item.id)+'].bindPopup(\''+str_Popop+'\');'
            sc_js += 'locs['+str(item.id)+'].setOpacity(0.9);'

    sc_scripts = _template.render(leafletjs = leafletjs, sc_js= sc_js)
    return render_template('topic.html', form=form, back_url = url_for('sc.topics'), caption = caption + str(id), id=id, sc_scripts = sc_scripts, o_current = o_current)

@sc_blueprint.route('/topics', methods=['GET', 'POST'])
@login_required
def topics():
    caption = 'Dossier/Records List '
    from auth import app, db
    from flask_paginate import Pagination, get_page_args
    from app.models import scTopic
    from sqlalchemy import or_, and_
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    per_page = 25*160
    params = {}
    if request.method == 'POST':
        if 'sm_search' in request.values:
            params['latlg'] = request.values.get('latlg', None, type=str)
            params['max_distance'] = request.values.get('max_distance', 300, type=int)
            params['querytext'] = request.values.get('querytext', None, type=str)
            if params['latlg'] is None or params['latlg']=='':
                params['latlg'] = None
            if params['querytext'] is None or params['querytext']=='':
                params['querytext'] = None
            print(params)
            pass
    if params.get('querytext', None) is not None:
        o_items = scTopic.query.filter(and_(scTopic.name.ilike('%'+params.get('querytext', '').lower() + "%")), scTopic.targetID==None).order_by(scTopic.id.asc()).paginate(page,per_page, False)
    else:
        o_items = scTopic.query.order_by(scTopic.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    form = FlaskForm()
    _template = Template(_sc_str_latlg_topic)
    leafletjs = url_for('static', filename='leaflet/leaflet.js')
    sc_js = ''
    locations = []
    for item in o_items.items:
        location = item.scLocations.all()
        locations+=location
    print(locations)
    if (len(locations))>0:
        sc_js += 'var locs = {}; \n '
        for item in locations:
            latlg = str(item.latlg)
            latitude = float(latlg.split(',')[0])
            longitude = float(latlg.split(',')[1])
            if item.sc_icon is not None:
                pass
                icon = ""
                icon += ";\n"
                icon += "var greenIcon = L.icon({"
                icon += 'iconUrl: "{}",'.format(item.sc_icon.get_icon_url())
                icon += "iconSize:     [64, 64],"
                # icon += "shadowSize:   [32, 32],"
                # icon += "iconAnchor:   [22, 22],"
                # icon += "shadowAnchor: [4, 62],"
                icon += "popupAnchor:  [0, -16]"
                icon += "});  \n "
                sc_js += icon
                sc_js += 'locs['+str(item.id)+'] = L.marker([parseFloat('+str(latitude)+'), parseFloat('+str(longitude)+')], {icon: greenIcon}, {title: "MAP location"}).addTo(map); \n '  
            else:
                sc_js += 'locs['+str(item.id)+'] = L.marker([parseFloat('+str(latitude)+'), parseFloat('+str(longitude)+')], {title: "MAP location"}).addTo(map); \n '  
            pass
            str_Popop = '<b><a href = "{}">seacomCam</a></b><br>'.format(url_for('sc.location', id=item.id))
            str_Popop += '<small><b>name:</b> {}</small><br>'.format(item.name)
            str_Popop += '<small><b>address:</b> {}</small><br>'.format(item.address)
            str_Popop += '<small><b>tel:</b> {}</small><br>'.format(item.phone)
            if item.scTopic:
                str_Popop += '<small><b>Topic:</b> <a href = "{}">{}</a></small><br>'.format(url_for('sc.topic', id=item.scTopic.id), item.scTopic.name)
            sc_js += 'locs['+str(item.id)+'].bindPopup(\''+str_Popop+'\');'
            sc_js += 'locs['+str(item.id)+'].setOpacity(0.9);'
        print(sc_js)
    

    # latlng_locs = [[15.7806659,105.9448516], [17.7806659,107.9448516]]
    # var locs = {}
    # for (let index = 0; index < latlng_locs.length; index++){
    #     locs[index] = L.marker([parseFloat(latlng_locs[index][0]), parseFloat(latlng_locs[index][1])], {title: "AIS LRIT", draggable: true}).addTo(map);
    # }
    sc_scripts = _template.render(leafletjs = leafletjs, sc_js= sc_js)
    return render_template('topics.html', o_items = o_items.items, caption = caption, pagination = pagination, edit_url = 'sc.topic', form = form, sc_scripts = sc_scripts, params = params)

# start of dossiers


@sc_blueprint.route('/get_keys', methods=['GET',"POST"])
def get_keys():
    import json
    type = request.values.get('type')
    value = request.values.get('value')
    if type is None or value is None:
        return []
    search_str = json.dumps([value])
    if search_str =='' or search_str is None:
        return []
    search_str = str(search_str).strip().replace('["','').replace('"]','').replace('\\','\\\\')
    if search_str =='':
        return []
    search_str = search_str.lower()
    from app.models import scEquipmentX
    from sqlalchemy import or_, and_

    _list = []
    target_type = request.values.get('target_type', None)
    o_items = scEquipmentX.query.filter(and_(scEquipmentX.entityComplex.like('%'+search_str + "%"))).order_by(scEquipmentX.id.asc()).limit(10)
    for item in o_items:
        resp = {}
        resp['name'] = "id: {} label: '{}' sn: {}".format(item.id,item.label,item.sn)
        resp['id'] = item.id
        _list.append(resp)
    return jsonify(_list)
# wav
# url_for('static', filename='sounds/test.wav')
from flask_cors import cross_origin
from flask import send_file
@sc_blueprint.route('/test.wav', methods=['GET', 'POST'])
@cross_origin()
def test_wav():
    # return root_save_path
    # url_for('static', filename='sounds/simple_marimba')
    wav_path = os.path.join(root_save_path,'app','static','sounds','test.wav')
    return send_file(
         wav_path, 
         mimetype="audio/wav", 
        #  as_attachment=True, 
        #  attachment_filename="test.wav"
         )
    print(os.path.join(root_save_path,'app','static','sounds','test.wav'))
    return 'hehe'
    pass

# vendor
# -------------------------------------------------------------------------------
# Temlate for update and list one table
# -------------------------------------------------------------------------------
@sc_blueprint.route('/vendor/<int:id>', methods=['GET', 'POST'])
@login_required
def vendor(id):
    from app.models import scVendor
    class xEmpty(scVendor):
        pass

    class EmptyForm(FlaskForm):
        code = StringField('code')
        name = StringField('name', validators=[Length(min=2, max=140)])
        address = StringField('address')
        phone = StringField('phone')
        website = StringField('website')
        email = StringField('email')
        note = StringField('note')
        submit = SubmitField('Submit')
    i_id = int(id)
    form = EmptyForm()
    if int(i_id) == 0:
        if form.validate_on_submit():
            try:
                o_new = xEmpty()
                form.populate_obj(o_new)
                db.session.add(o_new)
                db.session.commit()
                id = o_new.id
                return redirect(url_for('sc.vendor', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.vendor', id=id))
        return render_template('sc_vendor.html', form=form, back_url = url_for('sc.vendors'), caption = 'Seacom vendor')
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        if form.validate_on_submit():
            try:
                form.populate_obj(o_current)
                db.session.commit()
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        form = EmptyForm(obj=o_current)
    return render_template('sc_vendor.html', form=form, back_url = url_for('sc.vendors'), caption = 'Seacom vendor ' + str(id), )

@sc_blueprint.route('/vendors', methods=['GET', 'POST'])
@login_required
def vendors():
    from app.models import scVendor
    class xEmpty(scVendor):
        pass
    from app.forms import EmptyForm
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    per_page = 25*160
    o_items = xEmpty.query.order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_vendors.html', o_items = o_items.items, caption = 'vendors List', pagination = pagination, edit_url = 'sc.vendor')

# scUnit
# -------------------------------------------------------------------------------
# Temlate for update and list one table
# -------------------------------------------------------------------------------
@sc_blueprint.route('/unit/<int:id>', methods=['GET', 'POST'])
@login_required
def unit(id):
    from app.models import scUnit
    class xEmpty(scUnit):
        pass

    class EmptyForm(FlaskForm):
        code = StringField('code')
        name = StringField('name', validators=[Length(min=2, max=140)])
        address = StringField('address')
        phone = StringField('phone')
        email = StringField('email')
        note = StringField('note')
        submit = SubmitField('Submit')
    i_id = int(id)
    form = EmptyForm()
    if int(i_id) == 0:
        if form.validate_on_submit():
            try:
                o_new = xEmpty()
                form.populate_obj(o_new)
                db.session.add(o_new)
                db.session.commit()
                id = o_new.id
                return redirect(url_for('sc.unit', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.unit', id=id))
        return render_template('sc_unit.html', form=form, back_url = url_for('sc.units'), caption = 'Seacom unit', o_current = None)
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        if form.validate_on_submit():
            try:
                form.populate_obj(o_current)
                db.session.commit()
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        form = EmptyForm(obj=o_current)
    return render_template('sc_unit.html', form=form, back_url = url_for('sc.units'), caption = 'Seacom unit ' + str(id),o_current = o_current)

@sc_blueprint.route('/units', methods=['GET', 'POST'])
@login_required
def units():
    from app.models import scUnit
    class xEmpty(scUnit):
        pass
    from app.forms import EmptyForm
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    per_page = 25*160
    o_items = xEmpty.query.order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_units.html', o_items = o_items.items, caption = 'scUnits List', pagination = pagination, edit_url = 'sc.unit')


# scWarehouse
# -------------------------------------------------------------------------------
# Temlate for update and list one table
# -------------------------------------------------------------------------------
@sc_blueprint.route('/warehouse/<int:id>', methods=['GET', 'POST'])
@login_required
def warehouse(id):
    from app.models import scWarehouse
    class xEmpty(scWarehouse):
        pass

    class EmptyForm(FlaskForm):
        code = StringField('code')
        name = StringField('name', validators=[Length(min=2, max=140)])
        address = StringField('address')
        phone = StringField('phone')
        email = StringField('email')
        note = StringField('note')
        submit = SubmitField('Submit')
    i_id = int(id)
    form = EmptyForm()
    if int(i_id) == 0:
        if form.validate_on_submit():
            try:
                o_new = xEmpty()
                form.populate_obj(o_new)
                db.session.add(o_new)
                db.session.commit()
                id = o_new.id
                return redirect(url_for('sc.warehouse', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.warehouse', id=id))
        return render_template('sc_warehouse.html', form=form, back_url = url_for('sc.warehouses'), caption = 'Seacom warehouse')
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        if form.validate_on_submit():
            try:
                form.populate_obj(o_current)
                db.session.commit()
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        form = EmptyForm(obj=o_current)
    return render_template('sc_warehouse.html', form=form, back_url = url_for('sc.warehouses'), caption = 'Seacom warehouse ' + str(id), )

@sc_blueprint.route('/warehouses', methods=['GET', 'POST'])
@login_required
def warehouses():
    from app.models import scWarehouse
    class xEmpty(scWarehouse):
        pass
    from app.forms import EmptyForm
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    per_page = 25*160
    o_items = xEmpty.query.order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_warehouses.html', o_items = o_items.items, caption = 'warehouses List', pagination = pagination, edit_url = 'sc.warehouse')

# scProject
@sc_blueprint.route('/project/<int:id>', methods=['GET', 'POST'])
@login_required
def project(id):
    from app.models import scProject
    class xEmpty(scProject):
        pass

    class EmptyForm(FlaskForm):
        code = StringField('code')
        name = StringField('name', validators=[Length(min=2, max=140)])
        return_enable = BooleanField('Rent equipment (s)')
        address = StringField('address')
        phone = StringField('phone')
        email = StringField('email')
        note = StringField('note')
        submit = SubmitField('Submit')
    i_id = int(id)
    form = EmptyForm()
    if int(i_id) == 0:
        if form.validate_on_submit():
            try:
                o_new = xEmpty()
                form.populate_obj(o_new)
                db.session.add(o_new)
                db.session.commit()
                id = o_new.id
                return redirect(url_for('sc.project', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.project', id=id))
        return render_template('sc_project.html', form=form, back_url = url_for('sc.projects'), caption = 'Seacom project')
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        if form.validate_on_submit():
            try:
                form.populate_obj(o_current)
                db.session.commit()
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        form = EmptyForm(obj=o_current)
    return render_template('sc_project.html', form=form, back_url = url_for('sc.projects'), caption = 'Seacom project ' + str(id), )

@sc_blueprint.route('/projects', methods=['GET', 'POST'])
@login_required
def projects():
    from app.models import scProject
    class xEmpty(scProject):
        pass
    from app.forms import EmptyForm
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    per_page = 25*160
    o_items = xEmpty.query.order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_projects.html', o_items = o_items.items, caption = 'projects List', pagination = pagination, edit_url = 'sc.project')

# scEquipmentX
@sc_blueprint.route('/equipmentX/<int:id>', methods=['GET', 'POST'])
@login_required
def equipmentX(id):
    from app.models import scEquipmentX, scCalculationUnit, scVendor, scUnit, scProject, scContract, scWarehouse, scEquipmentXStatus, scRequestForm
    class xEmpty(scEquipmentX):
        pass
    rfs = scRequestForm.query.filter(and_(scRequestForm.state<5,scRequestForm.sc_request_type_id==1)).all()

    class EmptyForm(FlaskForm):
        label = StringField('label', validators=[Length(min=2, max=140)])
        pn_model = StringField('pn_model')
        sn = StringField('sn')
        sc_caculation_unit_id = SelectField('Đơn vị tính', choices=[], coerce=int, validate_choice=False)
        quantity = IntegerField('quantity')
        stock_node = StringField('stock_node')
        manufacture_date = StringField('Ngày SX')
        warranty_startdate = StringField('Ngày bảo hành')
        warranty_enddate = StringField('Ngày hết bảo hành')
        status = StringField('status')
        manufacture = StringField('manufacture')
        oc = StringField('original country')
        position = StringField('position')
        rack = StringField('rack')
        sc_supply_type_id = SelectField('Loại hàng hoá', choices=[], coerce=int, validate_choice=False)
        sc_vendor_id = SelectField('Hãng sản xuất', choices=[], coerce=int, validate_choice=False)
        sc_unit_id = SelectField('Thuộc đơn vị', choices=[], coerce=int, validate_choice=False)
        sc_project_id = SelectField('Thuộc dự án', choices=[], coerce=int, validate_choice=False)
        sc_contract_id = SelectField('Thuộc hợp đồng', choices=[], coerce=int, validate_choice=False)
        sc_warehouse_id = SelectField('Thuộc kho', choices=[], coerce=int, validate_choice=False)
        sc_equipmentx_status_id = SelectField('Trạng thái TB', choices=[], coerce=int, validate_choice=False) 
        sc_contact_id = SelectField('sc_contact_id', choices=[], coerce=int, validate_choice=False) 
        HScodeID = SelectField('HS code', choices=[], coerce=int, validate_choice=False)
        update_date = DateField('update_date')
        note = StringField('note')
        submit = SubmitField('Submit')
    i_id = int(id)
    form = EmptyForm()
    form = scEquipmentX().update_choices(form)
    if int(i_id) == 0:
        is_bypass = False
        if request.method == 'POST':
            form.validate_on_submit()
            err_fields = []
            for fieldName, errorMessages in form.errors.items():
                err_fields.append(fieldName)
            if err_fields == ['update_date']:
                is_bypass = True

        if form.validate_on_submit() or is_bypass:
            try:
                o_new = xEmpty()
                form =  scEquipmentX().set_choices(form)
                form.populate_obj(o_new)
                db.session.add(o_new)
                db.session.commit()
                o_new.save_entityComplex()
                db.session.commit()
                id = o_new.id
                return redirect(url_for('sc.equipmentX', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.equipmentX', id=id))
        return render_template('sc_equipmentX.html', form=form, back_url = url_for('sc.equipmentXs'), caption = 'Seacom equipmentX', o_current=None, rfs = rfs)
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        if request.method == 'POST':
            form =  scEquipmentX().set_choices(form)
        # form.populate_obj(o_current)
        is_bypass = False
        if request.method == 'POST':
            form.validate_on_submit()
            err_fields = []
            for fieldName, errorMessages in form.errors.items():
                err_fields.append(fieldName)
            if err_fields == ['update_date']:
                is_bypass = True
        if form.validate_on_submit() or is_bypass:
            try:
                form =  scEquipmentX().set_choices(form)
                form.populate_obj(o_current)
                o_current.save_entityComplex()
                db.session.commit()
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg+'xxx')
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(str(t_msg)+'xxx2', 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        form = EmptyForm(obj=o_current)
        form = scEquipmentX().update_choices(form)
    return render_template('sc_equipmentX.html', form=form, back_url = url_for('sc.equipmentXs'), caption = 'Seacom equipmentX ' + str(id), o_current= o_current, rfs = rfs)

@sc_blueprint.route('/equipmentXs', methods=['GET', 'POST'])
@login_required
def equipmentXs():
    from app.models import scEquipmentX
    class xEmpty(scEquipmentX):
        pass
    from app.forms import EmptyForm
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    per_page = 25*160
    # per_page = 10
    o_items = xEmpty.query.order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_equipmentXs.html', o_items = o_items.items, caption = 'equipmentXs List', pagination = pagination, edit_url = 'sc.equipmentX')

# scEquipmentXStatus

@sc_blueprint.route('/EquipmentXStatus/<int:id>', methods=['GET', 'POST'])
@login_required
def EquipmentXStatus(id):
    from app.models import scEquipmentXStatus
    class xEmpty(scEquipmentXStatus):
        pass

    class EmptyForm(FlaskForm):
        name = StringField('name', validators=[Length(min=2, max=140)])
        note = StringField('note')
        submit = SubmitField('Submit')
    i_id = int(id)
    form = EmptyForm()
    if int(i_id) == 0:
        if form.validate_on_submit():
            try:
                o_new = xEmpty()
                form.populate_obj(o_new)
                db.session.add(o_new)
                db.session.commit()
                id = o_new.id
                return redirect(url_for('sc.EquipmentXStatus', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.EquipmentXStatus', id=id))
        return render_template('sc_EquipmentXStatus.html', form=form, back_url = url_for('sc.EquipmentXStatuses'), caption = 'Seacom EquipmentXStatus')
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        if form.validate_on_submit():
            try:
                form.populate_obj(o_current)
                db.session.commit()
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        form = EmptyForm(obj=o_current)
    return render_template('sc_EquipmentXStatus.html', form=form, back_url = url_for('sc.EquipmentXStatuses'), caption = 'Seacom EquipmentXStatus ' + str(id), )

@sc_blueprint.route('/EquipmentXStatuses', methods=['GET', 'POST'])
@login_required
def EquipmentXStatuses():
    from app.models import scEquipmentXStatus
    class xEmpty(scEquipmentXStatus):
        pass
    from app.forms import EmptyForm
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    per_page = 25*160
    o_items = xEmpty.query.order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_EquipmentXStatuses.html', o_items = o_items.items, caption = 'EquipmentXStatuses List', pagination = pagination, edit_url = 'sc.EquipmentXStatus')


# scKingsat
@sc_blueprint.route('/kingsat/<int:id>', methods=['GET', 'POST'])
@login_required
def kingsat(id):
    from app.models import scKingsat
    class xEmpty(scKingsat):
        pass
    class EmptyForm(FlaskForm):
        u32_DrvID = StringField('u32_DrvID', validators=[Length(min=2, max=140)])
        modemsn = StringField('modemsn')
        name = StringField('name')
        vessel_name = StringField('vessel_name')
        imo = StringField('phone')
        mmsi = StringField('mmsi')
        callsign = StringField('callsign')
        acusn = StringField('acusn')
        antennasn = StringField('antennasn')
        note = StringField('note')
        status = SelectField('Status', choices=[
            (0, 'Manual OFF'),
            (1, 'Manual ON'), 
            (2, 'Auto (Based on Data)')
        ], default=2)
        submit = SubmitField('Submit')
    i_id = int(id)
    form = EmptyForm()
    if int(i_id) == 0:
        if form.validate_on_submit():
            try:
                o_new = xEmpty()
                form.populate_obj(o_new)
                db.session.add(o_new)
                db.session.commit()
                # Update entityComplex/search index after creating new record
                try:
                    o_new.save_entityComplex()
                except Exception:
                    pass
                id = o_new.id
                return redirect(url_for('sc.kingsat', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.kingsat', id=id))
        return render_template('sc_kingsat.html', form=form, back_url = url_for('sc.kingsats'), caption = 'Seacom kingsat')
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        if form.validate_on_submit():
            try:
                form.populate_obj(o_current)
                db.session.commit()
                # Update entityComplex/search index after editing record
                try:
                    o_current.save_entityComplex()
                except Exception:
                    pass
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        form = EmptyForm(obj=o_current)
    return render_template('sc_kingsat.html', form=form, back_url = url_for('sc.kingsats'), caption = 'Seacom kingsat ' + str(id), )

@sc_blueprint.route('/kingsats', methods=['GET', 'POST'])
@login_required
def kingsats():
    # Disable auto-sync on list view to prevent unintended overwrites/duplicates
    from app.models import scKingsat
    class xEmpty(scKingsat):
        pass
    from app.forms import EmptyForm
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    per_page = 25*160
    o_items = xEmpty.query.order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_kingsats.html', o_items = o_items.items, caption = 'kingsats List', pagination = pagination, edit_url = 'sc.kingsat')

@sc_blueprint.route('/kingsat_status/<int:id>', methods=['POST'])
@login_required
def kingsat_status(id):
    """Update Kingsat device status"""
    from app.models import scKingsat
    from flask import jsonify
    
    try:
        data = request.get_json()
        status = data.get('status', 2)
        
        # Validate status value
        if status not in [0, 1, 2]:
            return jsonify({'success': False, 'message': 'Invalid status value'})
        
        kingsat = scKingsat.query.get_or_404(id)
        kingsat.status = status
        db.session.commit()
        
        return jsonify({
            'success': True, 
            'message': f'Status updated to {"Manual OFF" if status == 0 else "Manual ON" if status == 1 else "Auto"}'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)})

# scCalculationUnit
@sc_blueprint.route('/CalculationUnit/<int:id>', methods=['GET', 'POST'])
@login_required
def CalculationUnit(id):
    from app.models import scCalculationUnit
    class xEmpty(scCalculationUnit):
        pass

    class EmptyForm(FlaskForm):
        code = StringField('code')
        name = StringField('name', validators=[Length(min=2, max=140)])
        note = StringField('note')
        submit = SubmitField('Submit')
    i_id = int(id)
    form = EmptyForm()
    if int(i_id) == 0:
        if form.validate_on_submit():
            try:
                o_new = xEmpty()
                form.populate_obj(o_new)
                db.session.add(o_new)
                db.session.commit()
                id = o_new.id
                return redirect(url_for('sc.CalculationUnit', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.CalculationUnit', id=id))
        return render_template('sc_caculationunit.html', form=form, back_url = url_for('sc.CalculationUnits'), caption = 'Seacom CalculationUnit')
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        if form.validate_on_submit():
            try:
                form.populate_obj(o_current)
                db.session.commit()
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        form = EmptyForm(obj=o_current)
    return render_template('sc_caculationunit.html', form=form, back_url = url_for('sc.CalculationUnits'), caption = 'Seacom CalculationUnit ' + str(id), )

@sc_blueprint.route('/CalculationUnits', methods=['GET', 'POST'])
@login_required
def CalculationUnits():
    from app.models import scCalculationUnit
    class xEmpty(scCalculationUnit):
        pass
    from app.forms import EmptyForm
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    per_page = 25*160
    o_items = xEmpty.query.order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_caculationunits.html', o_items = o_items.items, caption = 'CalculationUnits List', pagination = pagination, edit_url = 'sc.CalculationUnit')

# scSupplyType
@sc_blueprint.route('/SuppliesType/<int:id>', methods=['GET', 'POST'])
@login_required
def SuppliesType(id):
    from app.models import scSupplyType
    class xEmpty(scSupplyType):
        pass

    class EmptyForm(FlaskForm):
        code = StringField('code')
        name = StringField('name', validators=[Length(min=2, max=140)])
        note = StringField('note')
        submit = SubmitField('Submit')
    i_id = int(id)
    form = EmptyForm()
    if int(i_id) == 0:
        if form.validate_on_submit():
            try:
                o_new = xEmpty()
                form.populate_obj(o_new)
                db.session.add(o_new)
                db.session.commit()
                id = o_new.id
                return redirect(url_for('sc.SuppliesType', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.SuppliesType', id=id))
        return render_template('sc_suppliestype.html', form=form, back_url = url_for('sc.SuppliesTypes'), caption = 'Seacom SuppliesType')
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        if form.validate_on_submit():
            try:
                form.populate_obj(o_current)
                db.session.commit()
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        form = EmptyForm(obj=o_current)
    return render_template('sc_suppliestype.html', form=form, back_url = url_for('sc.SuppliesTypes'), caption = 'Seacom SuppliesType ' + str(id), )

@sc_blueprint.route('/SuppliesTypes', methods=['GET', 'POST'])
@login_required
def SuppliesTypes():
    from app.models import scSupplyType
    class xEmpty(scSupplyType):
        pass
    from app.forms import EmptyForm
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    per_page = 25*160
    o_items = xEmpty.query.order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_suppliestypies.html', o_items = o_items.items, caption = 'SuppliesTypes List', pagination = pagination, edit_url = 'sc.SuppliesType')

# scTopicType
@sc_blueprint.route('/TopicType/<int:id>', methods=['GET', 'POST'])
@login_required
def TopicType(id):
    from app.models import scTopicType
    class xEmpty(scTopicType):
        pass

    class EmptyForm(FlaskForm):
        code = StringField('code')
        name = StringField('name', validators=[Length(min=2, max=140)])
        note = StringField('note')
        submit = SubmitField('Submit')
    i_id = int(id)
    form = EmptyForm()
    if int(i_id) == 0:
        if form.validate_on_submit():
            try:
                o_new = xEmpty()
                form.populate_obj(o_new)
                db.session.add(o_new)
                db.session.commit()
                id = o_new.id
                return redirect(url_for('sc.TopicType', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.TopicType', id=id))
        return render_template('sc_topictype.html', form=form, back_url = url_for('sc.TopicTypes'), caption = 'Seacom TopicType')
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        if form.validate_on_submit():
            try:
                form.populate_obj(o_current)
                db.session.commit()
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        form = EmptyForm(obj=o_current)
    return render_template('sc_topictype.html', form=form, back_url = url_for('sc.TopicTypes'), caption = 'Seacom TopicType ' + str(id), )

@sc_blueprint.route('/TopicTypes', methods=['GET', 'POST'])
@login_required
def TopicTypes():
    from app.models import scTopicType
    class xEmpty(scTopicType):
        pass
    from app.forms import EmptyForm
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    per_page = 25*160
    o_items = xEmpty.query.order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_topictypies.html', o_items = o_items.items, caption = 'TopicTypes List', pagination = pagination, edit_url = 'sc.TopicType')

# requestform
# -------------------------------------------------------------------------------
# Temlate for update and list one table
# -------------------------------------------------------------------------------
@sc_blueprint.route('/requestform/<int:id>', methods=['GET', 'POST'])
@login_required
def requestform(id):
    from libs.oStates import WorkProcess
    from app.models import scRequestForm, scContact
    class xEmpty(scRequestForm):
        pass
    i_id = int(id)
    
    is_readonly = False
    if i_id>0:
        o_current = xEmpty.query.filter_by(id=id).first()
        if o_current and o_current.state >=3:
            is_readonly = True
        if o_current is None:
            return redirect(url_for('sc.choice'))

    class EmptyForm(FlaskForm):
        code = StringField('code')
        note = StringField('note')
        request_date = DateField("request_date")
        sc_contact_id = SelectField('sc_contact_id', choices=[], coerce=int, validate_choice=False)
        sc_request_type_id = SelectField('sc_request_type_id', choices=[], coerce=int, validate_choice=False)
        sc_unit_id = SelectField('sc_unit_id', choices=[], coerce=int, validate_choice=False)
        sc_warehouse_id = SelectField('sc_warehouse_id', choices=[], coerce=int, validate_choice=False)
        sc_project_id = SelectField('sc_project_id', choices=[], coerce=int, validate_choice=False)
        sc_contract_id = SelectField('sc_contract_id', choices=[], coerce=int, validate_choice=False)
        submits = []
        if i_id ==0:
            cmd = WorkProcess().canGo()[0]
            save = SubmitField(cmd)
            print('-----------------', cmd)
        else:
            o_current = xEmpty.query.filter_by(id=id).first()
            if o_current:
                states = WorkProcess(start_value=o_current.state).canGo()
                for state in states:
                    if state =='save':
                        save = SubmitField(state)
                    elif state =='produce':
                        produce = SubmitField(state)
                    elif state =='deliver':
                        deliver = SubmitField(state)
                    elif state =='archive':
                        archive = SubmitField(state)
                    elif state =='reject':
                        reject = SubmitField(state)
                    elif state =='review':
                        review = SubmitField(state)
                    elif state =='approve':
                        approve = SubmitField(state)
                    elif state =='publish':
                        publish = SubmitField(state)
                    elif state =='close':
                        close = SubmitField(state)
                    else:
                        submit = SubmitField(state+' ?')

    form = EmptyForm()
    if i_id == 0:
        sc_contact_id = request.args.get('sc_contact_id', 0, type=int)
        sc_request_type_id = request.args.get('sc_request_type_id', 0, type=int)
        sc_warehouse_id = request.args.get('sc_warehouse_id', 0, type=int)
        if sc_contact_id ==0 or sc_request_type_id ==0 or sc_warehouse_id ==0:
            return redirect(url_for('sc.choice'))
        else:
            rc = scContact.query.filter_by(id=sc_contact_id).first()
            form.sc_contact_id.data = sc_contact_id
            form.sc_request_type_id.data = sc_request_type_id
            form.sc_warehouse_id.data = sc_warehouse_id
            form.sc_unit_id.data = rc.sc_unit.id
    form = scRequestForm().update_choices(form)
    if int(i_id) == 0:
        if form.validate_on_submit():
            try:
                o_new = scRequestForm()
                form =  scRequestForm().set_choices(form)
                form.populate_obj(o_new)
                o_new.UserID = current_user.id
                db.session.add(o_new)
                db.session.commit()
                if o_new.code =='':
                    from libs.cloudCameras.functions import getCode 
                    _code = getCode('PYC')
                    o_new.code = 'PYC_{}'.format(str(_code).zfill(8))
                o_new.save_entityComplex()
                db.session.commit()
                id = o_new.id
                return redirect(url_for('sc.requestform', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.requestform', id=id))
        else:
            if request.method == 'POST':
                form.validate_on_submit()
                err_fields = {}
                for fieldName, errorMessages in form.errors.items():
                    err_fields[fieldName] = errorMessages
                if len(err_fields)>0:
                    t_msg = str(err_fields)
                    flash(t_msg)
            pass
        return render_template('sc_requestform.html', form=form, back_url = url_for('sc.requestforms'), caption = 'Seacom RequestForm', o_current = None)
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        if form.validate_on_submit():
            try:
                form =  scRequestForm().set_choices(form)
                form.populate_obj(o_current)
                wp = WorkProcess(start_value=o_current.state)
                states = wp.canGo()
                _state = ''
                for state in states:
                    if state in request.values:
                        _state =state
                        wp.Go(state)
                    o_current.state = wp.current_state_value
                if o_current.code =='':
                    from libs.cloudCameras.functions import getCode 
                    _code = getCode('PYC')
                    o_current.code = 'PYC_{}'.format(str(_code).zfill(8))
                o_current.save_entityComplex()
                db.session.commit()
                if _state =='close':
                    print('close')
                    o_current = xEmpty.query.filter_by(id=id).first()
                    o_current.to_close()
                    print('closed')
                    # ToDO
                    pass

                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.requestform', id=id))
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
            if request.method == 'GET' and 'action' in request.values:
                # TODO download docx here
                from flask import make_response
                from docxtpl import DocxTemplate, InlineImage
                from docx.shared import Mm
                context = {}
                import qrcode, io
                qr = qrcode.QRCode()
                _str = 'id {}_3'.format(o_current.id)
                qr.add_data(_str)
                img = qr.make_image()
                img_byte_arr = io.BytesIO()
                img.save(img_byte_arr, format='PNG')
                doc = DocxTemplate("xdocx/templates/rf.docx")
                QRcode = InlineImage(doc, image_descriptor=img_byte_arr, height=Mm(30))
                context['QRcode'] = QRcode
                if o_current.request_date:
                    context['_day'] = o_current.request_date.strftime('%d')
                    context['_month'] = o_current.request_date.strftime('%m')
                    context['_year'] = o_current.request_date.strftime('%Y')
                context['_fullname'] = o_current.sc_contact.fullname
                context['_code'] = o_current.code
                context['_description'] = o_current.note
                context['_warehouse'] = o_current.sc_warehouse.name
                if o_current.sc_request_type_id ==1:
                    context['_xuat'] = '[x]'
                if o_current.sc_request_type_id ==2:
                    context['_nhap'] = '[x]'
                context['_unit'] = o_current.sc_unit.name
                items = []
                stt = 0
                for o_item in o_current.sc_request_form_items:
                    stt +=1
                    item = {}
                    item['stt'] = stt
                    item['description'] = o_item.label
                    item['pn_model'] = o_item.pn_model
                    item['manufacture'] = o_item.manufacture
                    if o_item.request_date:
                        item['request_date'] = o_item.request_date.strftime('%d-%m-%Y')
                    if o_item.return_date:
                        item['return_date'] = o_item.return_date.strftime('%d-%m-%Y')
                    item['quantity'] = o_item.quantity
                    if o_item.scRequestForm.sc_project:
                        item['project_name'] = o_item.scRequestForm.sc_project.name
                    item['note'] =''
                    if o_item.return_enable:
                        item['note'] += '[x] yc trả; '
                    item['note'] += o_item.note
                    if o_item.scWarehouseInOutcode:
                        item['note'] += '/XNK: {}'.format(o_item.scWarehouseInOutcode.code)

                    if o_item.quantity_failure is not None and o_item.quantity_failure>0:
                        item['note'] += '| Không thuộc phiếu XNK: {}'.format(o_item.quantity_failure)
                    
                    items.append(item)
                context['items'] = items
                doc.render(context)
                doc_byte_arr = io.BytesIO()
                doc.save(doc_byte_arr)
                # img.save(img_byte_arr, format='PNG')
                doc_byte_arr = doc_byte_arr.getvalue()
                response = make_response(doc_byte_arr)
                response.headers['Content-Type'] = '"application/vnd.openxmlformats-officedocument.wordprocessingml.document"'
                return response
        form = EmptyForm(obj=o_current)
        form = scRequestForm().update_choices(form)
    return render_template('sc_requestform.html', form=form, back_url = url_for('sc.requestforms'), caption = 'Seacom requestform ' + str(id), o_current = o_current)

@sc_blueprint.route('/requestforms', methods=['GET', 'POST'])
@login_required
def requestforms():
    from app.models import scRequestForm
    class xEmpty(scRequestForm):
        pass
    from app.forms import EmptyForm
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    per_page = 25*160
    o_items = xEmpty.query.filter(scRequestForm.state<=5).order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_requestforms.html', o_items = o_items.items, caption = 'Request Form(s) List', pagination = pagination, edit_url = 'sc.requestform')

# requestformitem
@sc_blueprint.route('/requestformitem/<int:rq_id>/<int:id>', methods=['GET', 'POST'])
@login_required
def requestformitem(rq_id, id):
    from app.models import scRequestFormItem, scRequestForm
    class xEmpty(scRequestFormItem):
        pass
    rq_id =int(rq_id) 
    i_id = int(id)
    rc = scRequestForm.query.filter_by(id=rq_id).first()
    class EmptyForm(FlaskForm):
        # description = StringField('description')
        label = StringField('label')
        request_date = DateField("request_date", validators=None)
        if rc.sc_request_type_id==2:
            pn_model = StringField('pn_model')
            sn = StringField('sn')
            manufacture = StringField('manufacture')
            oc = StringField('oc')
            sc_vendor_id = SelectField('sc_vendor_id', choices=[], coerce=int, validate_choice=False)
            sc_equipmentx_status_id = SelectField('sc_equipmentx_status_id', choices=[], coerce=int, validate_choice=False)
        else:
            return_enable = BooleanField('Request Return')
            return_date = DateField("return_date", validators=None)
            sc_equipmentx_id = SelectField('sc_equipmentx_id', choices=[], coerce=int, validate_choice=False)
            sn = StringField('sn')
        quantity = IntegerField('quantity')
        if rc.sc_request_type_id==2:
            sc_caculation_unit_id = SelectField('sc_caculation_unit_id', choices=[], coerce=int, validate_choice=False)
        sc_warehouse_inout_code_id = SelectField('sc_warehouse_inout_code_id', choices=[], coerce=int, validate_choice=False)
        position = StringField('position')
        rack = StringField('rack')
        note = StringField('note')
        submit = SubmitField('submit')
    form = EmptyForm()
    form = scRequestFormItem().update_choices(form, sc_request_form_id = rq_id)
    if int(i_id) == 0:
        is_bypass = False
        if request.method == 'POST':
            form.validate_on_submit()
            err_fields = []
            for fieldName, errorMessages in form.errors.items():
                err_fields.append(fieldName)
            if err_fields == ['request_date'] or err_fields == ['request_date', 'return_date'] or err_fields == ['return_date', 'request_date'] or err_fields == ['return_date']:
                is_bypass = True

        if form.validate_on_submit() or is_bypass:
            try:
                o_new = xEmpty()
                form =  scRequestFormItem().set_choices(form)
                o_new.sc_request_form_id = rq_id
                form.populate_obj(o_new)
                
                    
                db.session.add(o_new)
                db.session.commit()
                if o_new.sc_equipmentx:
                    o_new.label = o_new.sc_equipmentx.label
                    o_new.pn_model = o_new.sc_equipmentx.pn_model
                    o_new.manufacture = o_new.sc_equipmentx.manufacture
                    o_new.oc = o_new.sc_equipmentx.oc
                    o_new.sc_vendor_id = o_new.sc_equipmentx.sc_vendor_id
                    o_new.sc_equipmentx_status_id = o_new.sc_equipmentx.sc_equipmentx_status_id
                    o_new.sc_caculation_unit_id = o_new.sc_equipmentx.sc_caculation_unit_id
                db.session.commit()
                # rc.save_entityComplex()
                # db.session.commit()
                id = o_new.id
                return redirect(url_for('sc.requestformitem', rq_id= rq_id, id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
                print(flash)
            return redirect(url_for('sc.requestformitem', rq_id= rq_id, id=id))
        else:
            if request.method == 'POST':
                form.validate_on_submit()
                err_fields = {}
                for fieldName, errorMessages in form.errors.items():
                    err_fields[fieldName] = errorMessages
                if len(err_fields)>0:
                    t_msg = str(err_fields)
                    flash(t_msg)
            if request.method == 'GET':
                if 'eq_id' in request.values:
                    eq_id = int(request.values['eq_id'])
                    form.sc_equipmentx_id.data = eq_id
                    form.quantity.data = 1
                    
        return render_template('sc_requestformitem.html', form=form, back_url = url_for('sc.requestform', id = rq_id), caption = 'Seacom RequestForm item', o_current = None, rc = rc)
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        is_bypass = False
        if request.method == 'POST':
            form.validate_on_submit()
            err_fields = []
            for fieldName, errorMessages in form.errors.items():
                err_fields.append(fieldName)
            if err_fields == ['request_date'] or err_fields == ['request_date', 'return_date'] or err_fields == ['return_date', 'request_date'] or err_fields == ['return_date']:
                is_bypass = True
        if form.validate_on_submit() or is_bypass:
            try:
                form =  scRequestFormItem().set_choices(form)
                form.populate_obj(o_current)
                o_current.sc_request_form_id = rq_id
                if o_current.sc_equipmentx:
                    o_current.label = o_current.sc_equipmentx.label
                    o_current.pn_model = o_current.sc_equipmentx.pn_model
                    o_current.manufacture = o_current.sc_equipmentx.manufacture
                    o_current.oc = o_current.sc_equipmentx.oc
                    o_current.sc_vendor_id = o_current.sc_equipmentx.sc_vendor_id
                    o_current.sc_equipmentx_status_id = o_current.sc_equipmentx.sc_equipmentx_status_id
                db.session.commit()
                # rc.save_entityComplex()
                # db.session.commit()
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.requestformitem', rq_id= rq_id, id=id))
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        form = EmptyForm(obj=o_current)
        form = scRequestFormItem().update_choices(form, sc_request_form_id = rq_id)
    return render_template('sc_requestformitem.html', form=form, back_url = url_for('sc.requestform', id = rq_id), caption = 'Seacom requestform item ' + str(id), o_current = o_current, rc = rc)

@sc_blueprint.route('/updaterequestformitem/<int:rq_id>/<int:id>', methods=['GET', 'POST'])
@login_required
def updaterequestformitem(rq_id, id):
    from app.models import scRequestFormItem, scRequestForm
    class xEmpty(scRequestFormItem):
        pass
    rq_id =int(rq_id) 
    i_id = int(id)
    rc = scRequestForm.query.filter_by(id=rq_id).first()
    o_current = xEmpty.query.filter_by(id=i_id).first()
    isReturn = False
    class EmptyForm(FlaskForm):
        if rc.sc_request_type_id==1:
            _str = 'Return equipment'
            if o_current.quantity>0:
                isReturn = False
                if o_current.return_enable: 
                    isReturn = True
                if o_current.scRequestForm.sc_project:
                    if o_current.scRequestForm.sc_project.return_enable:
                        _str = 'Return equipment (by rented project)'
                        isReturn = True
                if isReturn:
                    returned = BooleanField(_str)
                    returned_date = DateField("returned_date", validators=None)
        note = StringField('note')
        submit = SubmitField('submit')
    form = EmptyForm()
    if int(i_id) == 0:
        return 'updaterequestformitem'
    if int(i_id) != 0:
        # o_current = xEmpty.query.filter_by(id=id).first()
        is_bypass = False
        if request.method == 'POST':
            form.validate_on_submit()
            err_fields = []
            for fieldName, errorMessages in form.errors.items():
                err_fields.append(fieldName)
            if err_fields == ['returned_date'] and 'returned' in form:
                if form.returned.data ==False:
                    is_bypass = True
        if form.validate_on_submit() or is_bypass:
            try:
                form.populate_obj(o_current)
                if 'returned' in form:
                    if form.returned.data == True:
                        eq = o_current.sc_equipmentx
                        quantity = o_current.quantity
                        o_current.quantity_return = quantity
                        o_current.quantity = 0
                        eq.quantity = eq.quantity + quantity
                db.session.commit()
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.updaterequestformitem', rq_id= rq_id, id=id))
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        if request.method == 'GET' and 'action' in request.values:
                # TODO download docx here
                from flask import make_response
                from docxtpl import DocxTemplate, InlineImage
                from docx.shared import Mm
                context = {}
                import qrcode, io
                qr = qrcode.QRCode()
                _str = 'id {}_5'.format(o_current.id)
                qr.add_data(_str)
                img = qr.make_image()
                img_byte_arr = io.BytesIO()
                img.save(img_byte_arr, format='PNG')
                doc = DocxTemplate("xdocx/templates/rf_inout.docx")
                QRcode = InlineImage(doc, image_descriptor=img_byte_arr, height=Mm(30))
                context['QRcode'] = QRcode
                if o_current.returned_date:
                    context['_day'] = o_current.returned_date.strftime('%d')
                    context['_month'] = o_current.returned_date.strftime('%m')
                    context['_year'] = o_current.returned_date.strftime('%Y')
                context['_fullname'] = o_current.scRequestForm.sc_contact.fullname
                if not o_current.code_return:
                    from libs.cloudCameras.functions import getCode
                    _code = getCode('PNK')
                    o_current.code_return = 'PNK_{}'.format(str(_code).zfill(8))
                    db.session.commit()
                context['_code'] = o_current.code_return
                context['_description'] = '[x] trả lại thiết bị. '+str(o_current.note)
                context['_warehouse'] = o_current.scRequestForm.sc_warehouse.name
                if o_current.scRequestForm.sc_request_type_id ==2:
                    context['_inout1'] = 'XUẤT'
                    context['_inout2'] = 'xuất'
                    context['_inout3'] = 'nhận'
                if o_current.scRequestForm.sc_request_type_id ==1:
                    context['_inout1'] = 'NHẬP'
                    context['_inout2'] = 'nhập'
                    context['_inout3'] = 'giao'
                context['_xnk_code']  = o_current.scRequestForm.code
                context['_unit'] = o_current.scRequestForm.sc_unit.name
                items = []
                stt = 0
                for o_item in o_current.scRequestForm.sc_request_form_items:
                    stt +=1
                    item = {}
                    item['stt'] = stt
                    if o_item.id == o_current.id:
                        item['description'] = '[x] TB trả lại - {}. '.format(o_item.label)
                    else:
                        if o_item.quantity_return:
                            item['description'] = '[ ] cùng PYC - [{}] '.format(o_item.label)
                        else:
                            item['description'] = '[ ] cùng PYC - [{}] '.format(o_item.label)
                    item['pn_model'] = o_item.pn_model
                    item['sn'] = o_item.sn
                    item['oc'] = o_item.oc
                    item['manufacture'] = o_item.manufacture
                    if o_item.sc_equipmentx:
                        if o_item.sc_equipmentx.sc_equipmentx_status:
                            item['status'] = o_item.sc_equipmentx.sc_equipmentx_status.name
                        item['sc_caculation_unit'] = o_item.sc_equipmentx.sc_caculation_unit.code
                    else:
                        if o_item.sc_equipmentx_status:
                            item['status'] = o_item.sc_equipmentx_status.name
                        if o_item.sc_caculation_unit:
                            item['sc_caculation_unit'] = o_item.sc_caculation_unit.code
                        pass
                    if o_item.id == o_current.id:
                        item['quantity'] = o_item.quantity_return
                    else:
                        item['quantity'] = ''
                    if o_item.scRequestForm.sc_project:
                        item['project_name'] = o_item.scRequestForm.sc_project.name
                    item['note'] = ''
                    if o_item.quantity>0:
                        isReturn = False
                        if o_item.return_enable: 
                            isReturn = True
                        if o_item.scRequestForm.sc_project:
                            if o_item.scRequestForm.sc_project.return_enable:
                                isReturn = True
                    if isReturn and o_item.id != o_current.id:
                        item['note'] += '[x] yc trả; '
                        if o_item.return_date:
                            item['note'] += 'trả ngày {}; '.format(o_item.return_date.strftime('%d-%m-%Y'))
                            pass
                    elif o_item.id != o_current.id:
                        item['note'] = '[x] Đã trả '

                    item['note'] += o_item.note
                    items.append(item)
                context['items'] = items
                doc.render(context)
                doc_byte_arr = io.BytesIO()
                doc.save(doc_byte_arr)
                # img.save(img_byte_arr, format='PNG')
                doc_byte_arr = doc_byte_arr.getvalue()
                response = make_response(doc_byte_arr)
                response.headers['Content-Type'] = '"application/vnd.openxmlformats-officedocument.wordprocessingml.document"'
                return response
        form = EmptyForm(obj=o_current)
        form = scRequestFormItem().update_choices(form, sc_request_form_id = rq_id)
    return render_template('sc_update_requestformitem.html', form=form, back_url = url_for('sc.stockinouts'), caption = 'Seacom Update requestform item ' + str(id), o_current = o_current, rc = rc)


# requestformitem
@sc_blueprint.route('/warehouseinoutcode/<int:rq_id>/<int:id>', methods=['GET', 'POST'])
@login_required
def warehouseinoutcode(rq_id, id):
    from app.models import scWarehouseInOutcode, scRequestForm
    from libs.oStates import WorkProcess
    class xEmpty(scWarehouseInOutcode):
        pass
    rq_id =int(rq_id) 
    i_id = int(id)
    class EmptyForm(FlaskForm):
        code = StringField('code')
        update_date = DateField("update_date", validators=None)
        note = StringField('note')
        if int(i_id) > 0:
            o_current = xEmpty.query.filter_by(id=id).first()
            if WorkProcess(start_value=o_current.scRequestForm.state).canLock():
                islock = BooleanField('lock')
        eqs = MultiCheckboxField('select items', choices=[], coerce=int, validate_choice=False)
        submit = SubmitField('submit')
    form = EmptyForm()
    rc = scRequestForm.query.filter_by(id=rq_id).first()
    form.eqs.choices = rc.get_items()
    if int(i_id) == 0:
        is_bypass = False
        # if request.method == 'POST':
        #     form.validate_on_submit()
        #     err_fields = []
        #     for fieldName, errorMessages in form.errors.items():
        #         err_fields.append(fieldName)
        #     if err_fields == ['update_date']:
        #         is_bypass = True

        if form.validate_on_submit() or is_bypass:
            try:
                o_new = scWarehouseInOutcode()
                o_new.sc_request_form_id = rq_id
                form.populate_obj(o_new)
                
                db.session.add(o_new)
                db.session.commit()
                if o_new.code =='':
                    from libs.cloudCameras.functions import getCode
                    if o_new.scRequestForm.sc_request_type_id ==1:
                        _code = getCode('PXK')
                        o_new.code = 'PXK_{}'.format(str(_code).zfill(8))
                    else:
                        _code = getCode('PNK')
                        o_new.code = 'PNK_{}'.format(str(_code).zfill(8))
                    db.session.commit()
                id = o_new.id
                added_ids = [_i[0] for _i in rc.get_added_items(sc_warehouse_inout_code_id = o_new.id)]
                for _itemn in rc.sc_request_form_items:
                    if _itemn.id in added_ids:
                        _itemn.sc_warehouse_inout_code_id = None
                        db.session.commit()
                _ids = form.eqs.data
                for _itemn in rc.sc_request_form_items:
                    if _itemn.id in _ids:
                        _itemn.sc_warehouse_inout_code_id = o_new.id
                        db.session.commit()
                    pass
                return redirect(url_for('sc.warehouseinoutcode', rq_id= rq_id, id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
                print(flash)
            return redirect(url_for('sc.warehouseinoutcode', rq_id= rq_id, id=id))
        else:
            if request.method == 'POST':
                form.validate_on_submit()
                err_fields = {}
                for fieldName, errorMessages in form.errors.items():
                    err_fields[fieldName] = errorMessages
                if len(err_fields)>0:
                    t_msg = str(err_fields)
                    flash(t_msg)
        return render_template('sc_requestformitem.html', form=form, back_url = url_for('sc.requestform', id = rq_id), caption = 'Seacom warehouseinoutcode item', o_current = None, rc = rc)
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        is_bypass = False
        if request.method == 'POST':
            form.validate_on_submit()
            err_fields = []
            for fieldName, errorMessages in form.errors.items():
                err_fields.append(fieldName)
            if err_fields == ['update_date']:
                is_bypass = True
        if form.validate_on_submit() or is_bypass:
            try:
                form.populate_obj(o_current)
                o_current.sc_request_form_id = rq_id
                if o_current.code =='':
                    from libs.cloudCameras.functions import getCode
                    if o_current.scRequestForm.sc_request_type_id ==1:
                        _code = getCode('PXK')
                        o_current.code = 'PXK_{}'.format(str(_code).zfill(8))
                    else:
                        _code = getCode('PNK')
                        o_current.code = 'PNK_{}'.format(str(_code).zfill(8))
                db.session.commit()
                t_msg = 'Success'
                added_ids = [_i[0] for _i in rc.get_added_items(sc_warehouse_inout_code_id = o_current.id)]
                for _itemn in rc.sc_request_form_items:
                    if _itemn.id in added_ids:
                        _itemn.sc_warehouse_inout_code_id = None
                        db.session.commit()
                _ids = form.eqs.data
                for _itemn in rc.sc_request_form_items:
                    if _itemn.id in _ids:
                        _itemn.sc_warehouse_inout_code_id = o_current.id
                        db.session.commit()
                    pass
                if 'islock' in form:
                    if form.islock.data == True:
                        print('TODO-update')
                        rc.to_close(item_id=i_id)

                print(_ids)
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.warehouseinoutcode', rq_id= rq_id, id=id))
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        if request.method == 'GET' and 'action' in request.values:
                # TODO download docx here
                from flask import make_response
                from docxtpl import DocxTemplate, InlineImage
                from docx.shared import Mm
                context = {}
                import qrcode, io
                qr = qrcode.QRCode()
                _str = 'id {}_4'.format(o_current.id)
                qr.add_data(_str)
                img = qr.make_image()
                img_byte_arr = io.BytesIO()
                img.save(img_byte_arr, format='PNG')
                doc = DocxTemplate("xdocx/templates/rf_inout.docx")
                QRcode = InlineImage(doc, image_descriptor=img_byte_arr, height=Mm(30))
                context['QRcode'] = QRcode
                if o_current.update_date:
                    context['_day'] = o_current.update_date.strftime('%d')
                    context['_month'] = o_current.update_date.strftime('%m')
                    context['_year'] = o_current.update_date.strftime('%Y')
                context['_fullname'] = o_current.scRequestForm.sc_contact.fullname
                context['_code'] = o_current.code
                context['_description'] = o_current.note
                context['_warehouse'] = o_current.scRequestForm.sc_warehouse.name
                if o_current.scRequestForm.sc_request_type_id ==1:
                    context['_inout1'] = 'XUẤT'
                    context['_inout2'] = 'xuất'
                    context['_inout3'] = 'nhận'
                if o_current.scRequestForm.sc_request_type_id ==2:
                    context['_inout1'] = 'NHẬP'
                    context['_inout2'] = 'nhập'
                    context['_inout3'] = 'giao'
                context['_xnk_code']  = o_current.scRequestForm.code
                context['_unit'] = o_current.scRequestForm.sc_unit.name
                items = []
                stt = 0
                for o_item in o_current.sc_request_form_items:
                    stt +=1
                    item = {}
                    item['stt'] = stt
                    item['description'] = o_item.label
                    item['pn_model'] = o_item.pn_model
                    item['sn'] = o_item.sn
                    item['oc'] = o_item.oc
                    item['manufacture'] = o_item.manufacture
                    if o_item.sc_equipmentx:
                        if o_item.sc_equipmentx.sc_equipmentx_status:
                            item['status'] = o_item.sc_equipmentx.sc_equipmentx_status.name
                        item['sc_caculation_unit'] = o_item.sc_equipmentx.sc_caculation_unit.code
                    else:
                        if o_item.sc_equipmentx_status:
                            item['status'] = o_item.sc_equipmentx_status.name
                        if o_item.sc_caculation_unit:
                            item['sc_caculation_unit'] = o_item.sc_caculation_unit.code
                        pass
                    item['quantity'] = o_item.quantity
                    if o_item.scRequestForm.sc_project:
                        item['project_name'] = o_item.scRequestForm.sc_project.name
                    item['note'] = ''
                    if o_item.return_enable:
                        item['note'] += '[x] yc trả; '
                        if o_item.return_date:
                            item['note'] += 'trả ngày {}; '.format(o_item.return_date.strftime('%d-%m-%Y'))
                            pass
                    item['note'] += o_item.note
                    items.append(item)
                context['items'] = items
                doc.render(context)
                doc_byte_arr = io.BytesIO()
                doc.save(doc_byte_arr)
                # img.save(img_byte_arr, format='PNG')
                doc_byte_arr = doc_byte_arr.getvalue()
                response = make_response(doc_byte_arr)
                response.headers['Content-Type'] = '"application/vnd.openxmlformats-officedocument.wordprocessingml.document"'
                return response
        form = EmptyForm(obj=o_current)
        form.eqs.choices = rc.get_items()+rc.get_added_items(sc_warehouse_inout_code_id = o_current.id)
        form.eqs.data = [_i[0] for _i in rc.get_added_items(sc_warehouse_inout_code_id = o_current.id)]
        
        
    return render_template('sc_requestformitem.html', form=form, back_url = url_for('sc.requestform', id = rq_id), caption = 'Seacom warehouseinoutcode item ' + str(id), o_current = o_current, rc = rc)
# 
# end of requestformitem
# stock inout

@sc_blueprint.route('/stockinouts', methods=['GET', 'POST'])
@login_required
def stockinouts():
    from app.models import scRequestFormItem
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    per_page = 25*160
    o_items = scRequestFormItem.query.order_by(scRequestFormItem.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('sc_stock_inouts.html', o_items = o_items.items, caption = 'In/Out stock monitor', pagination = pagination)

# end of stock inout
@sc_blueprint.route('/note/',defaults={'pars': ''}, methods=['GET', 'POST'])
@sc_blueprint.route('/note/<path:pars>', methods=['GET', 'POST'])
def note(pars):
    # type/item_id/id
    params = str(pars).split('/')
    params.reverse()
    id = 0
    item_id = 0
    type = 0
    if len(params)>=1:
        _vals = re.findall(r'\d+', params[0])
        if len(_vals)>=1:
            id = int(_vals[0])
        if len(params)>=2:
            _vals = re.findall(r'\d+', params[1])
            if len(_vals)>=1:
                item_id = int(_vals[0])
        if len(params)>=3:
            _vals = re.findall(r'\d+', params[2])
            if len(_vals)>=1:
                type = int(_vals[0])
    if item_id ==0:
        return "note"
    if type ==0 or type==1:
        eq_id = item_id
    else:
        return "note"
    # restart again
    from app.models import scNote
    from libs.oStates import DocWorkProcess
    class xEmpty(scNote):
        pass
    eq_id =int(eq_id) 
    i_id = int(id)
    class EmptyForm(FlaskForm):
        note = TextAreaField('note')
        note_date = DateField("note_date", validators=None)
        sc_contact_id = SelectField('sc_contact_id', choices=[], coerce=int, validate_choice=False)
        sc_unit_id = SelectField('sc_unit_id', choices=[], coerce=int, validate_choice=False)
        sc_request_type_id = SelectField('sc_request_type_id', choices=[], coerce=int, validate_choice=False)
        sc_project_id = SelectField('sc_project_id', choices=[], coerce=int, validate_choice=False)
        sc_warehouse_id = SelectField('sc_warehouse_id', choices=[], coerce=int, validate_choice=False)
        if i_id ==0:
            cmd = DocWorkProcess().canGo()[0]
            save = SubmitField(cmd)
        else:
            o_current = xEmpty.query.filter_by(id=id).first()
            if o_current:
                states = DocWorkProcess(start_value=o_current.state).canGo()
                for state in states:
                    if state =='save':
                        save = SubmitField(state)
                    elif state =='produce':
                        produce = SubmitField(state)
                    elif state =='deliver':
                        deliver = SubmitField(state)
                    elif state =='archive':
                        archive = SubmitField(state)
                    elif state =='reject':
                        reject = SubmitField(state)
                    elif state =='review':
                        review = SubmitField(state)
                    elif state =='approve':
                        approve = SubmitField(state)
                    elif state =='publish':
                        publish = SubmitField(state)
                    elif state =='close':
                        close = SubmitField(state)
                    else:
                        submit = SubmitField(state+' ?')

    form = EmptyForm()
    form = scNote().update_choices(form)
    if int(i_id) == 0:
        is_bypass = False
        if request.method == 'POST':
            form.validate_on_submit()
            err_fields = []
            for fieldName, errorMessages in form.errors.items():
                err_fields.append(fieldName)
            if err_fields == ['note_date']:
                is_bypass = True

        if form.validate_on_submit() or is_bypass:
            try:
                o_new = xEmpty()
                form =  scNote().set_choices(form)
                form.populate_obj(o_new)
                if type==0:
                    o_new.sc_equipmentx_id = eq_id
                else:
                    o_new.sc_request_form_item_id = eq_id
                o_new.UserID = current_user.id
                db.session.add(o_new)
                db.session.commit()
                id = o_new.id
                o_new.save_entityComplex()
                db.session.commit()

                return redirect(url_for('sc.note', pars = '{}/{}/{}'.format(type, eq_id,id)))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
                print(flash)
            return redirect(url_for('sc.note', pars = '{}/{}/{}'.format(type, eq_id,id)))
        else:
            for fieldName, errorMessages in form.errors.items():
                for err in errorMessages:
                    print(fieldName, err)
        if type==0:
            back_url = url_for('sc.equipmentX', id = eq_id)
        elif type==1:
            from app.models import scRequestFormItem
            rq = scRequestFormItem.query.filter_by(id = eq_id).first()
            back_url = url_for('sc.updaterequestformitem', rq_id = rq.scRequestForm.id, id =eq_id)
        return render_template('sc_note.html', form=form, back_url = back_url, caption = 'Seacom Note item', o_current = None)
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        is_bypass = False
        if request.method == 'POST':
            form.validate_on_submit()
            err_fields = []
            for fieldName, errorMessages in form.errors.items():
                err_fields.append(fieldName)
            if err_fields == ['note_date']:
                is_bypass = True
        if form.validate_on_submit() or is_bypass:
            try:
                form =  scNote().set_choices(form)
                form.populate_obj(o_current)
                # if type==0:
                #     o_current.sc_equipmentx_id = eq_id
                # else:
                #     o_current.sc_request_form_item_id = eq_id
                # o_current.sc_equipmentx_id = eq_id
                wp = DocWorkProcess(start_value=o_current.state)
                states = wp.canGo()
                for state in states:
                    if state in request.values:
                        wp.Go(state)
                    o_current.state = wp.current_state_value
                o_current.save_entityComplex()
                db.session.commit()
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('sc.note', pars = '{}/{}/{}'.format(type, eq_id,id)))
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        form = EmptyForm(obj=o_current)
        form = scNote().update_choices(form)
        if type==0:
            back_url = url_for('sc.equipmentX', id = eq_id)
        elif type==1:
            from app.models import scRequestFormItem
            rq = scRequestFormItem.query.filter_by(id = eq_id).first()
            back_url = url_for('sc.updaterequestformitem', rq_id = rq.scRequestForm.id, id =eq_id)
    return render_template('sc_note.html', form=form, back_url = back_url, caption = 'Seacom Note item ' + str(id), o_current = o_current)

@sc_blueprint.route('/choice', methods=['GET', 'POST'])
@login_required
def choice():
    from app.models import scContact, scRequestType, scWarehouse
    class EmptyForm(FlaskForm):
        sc_contact_id = SelectField('sc_contact_id', choices=[], coerce=int, validate_choice=False)
        sc_request_type_id = SelectField('sc_request_type_id', choices=[], coerce=int, validate_choice=False)
        sc_warehouse_id = SelectField('sc_warehouse_id', choices=[], coerce=int, validate_choice=False)
        submit = SubmitField('go')
    form = EmptyForm()
    form.sc_contact_id.choices = scContact().get_choice(no_choice=False)
    form.sc_request_type_id.choices = scRequestType().get_choice(no_choice=False)
    form.sc_warehouse_id.choices = scWarehouse().get_choice(no_choice=False)
    if form.validate_on_submit():
        return redirect('{}?sc_contact_id={}&sc_request_type_id={}&sc_warehouse_id={}'.format(url_for('sc.requestform', id=0),form.sc_contact_id.data,form.sc_request_type_id.data,form.sc_warehouse_id.data))
    return render_template('sc_choice.html', form=form, back_url = url_for('sc.requestforms'), caption = 'Seacom choice')
# 
def textHighLight(_text, _search):
    resp = _text.replace(_search, '<mark>{}</mark>'.format(_search))
    return resp

@sc_blueprint.route('/search', methods=['GET', 'POST'])
def search():
    page = request.args.get('page', 1, type=int)
    class EmptyForm(FlaskForm):
        querytext = StringField('querytext', validators=[DataRequired(), Length(min=1, message=('Your message is too short.'))])
        submit = SubmitField('Submit')
    form = EmptyForm()
    form.querytext.raw_data = None
    querystring = request.args.get('querystring', '', type=str)
    querystring = querystring.lower().strip()
    items = []
    users = User.query.order_by(User.id.asc()).all()
    if len(querystring)>1:
        import json
        from app.models import scEntityComplex, scAttachment, scRequestForm
        o_items = scEntityComplex.query.filter(and_(scEntityComplex.entityComplex.like('%'+querystring + "%"))).order_by(scEntityComplex.id.asc()).limit(500)
        for o_item in o_items:
            item = {}
            item['collection'] = o_item.collection
            item['link'] = o_item.link
            item['entityComplex'] = o_item.s_entityComplex
            item['entityComplex'] = textHighLight(str(item['entityComplex']),querystring)
            items.append(item)

        items += scAttachment().search(querystring)
    

    return render_template('search.html', querystring = querystring, form = form, items = items, users= users)
@sc_blueprint.route('/qrcode/',defaults={'pars': ''}, methods=['GET', 'POST'])
@sc_blueprint.route('/qrcode/<path:pars>', methods=['GET', 'POST'])
def qrcode(pars):
    params = str(pars).split('/')
    params.reverse()
    id = 0
    type = 0
    if len(params)>=1:
        _vals = re.findall(r'\d+', params[0])
        if len(_vals)>=1:
            id = int(_vals[0])
        if len(params)>=2:
            _vals = re.findall(r'\d+', params[1])
            if len(_vals)>=1:
                type = int(_vals[0])
    if id ==0:
        return "QRcode"
    _str = "id: {}_{}".format(id, type)
    from flask import make_response
    import qrcode, io

    qr = qrcode.QRCode()
    qr.add_data(_str)
    img = qr.make_image()
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='PNG')
    img_byte_arr = img_byte_arr.getvalue()
    response = make_response(img_byte_arr)
    response.headers['Content-Type'] = 'image/png'
    return response

@sc_blueprint.route('/readqrcode', methods=['GET', 'POST'])
def readqrcode():
    _str = 'id: 1_1 equipments: [1. id: 12 sn: A7U-C000002010, 2. id: 1 sn: MDM500, 3. id: 2 sn: AZ750, 4. id: 4 sn: AZ210]'
    _str = ''
    data = request.values
    if "QUcode" in data:
        _str = str(data['QUcode'])
    _params = str(_str).split(' ')
    
    id = 0
    type = 0
    rcTopic = None
    rcEquipment = None
    rcInfor = None
    if len(_params)>=2:
        params = _params[1].split('_')
        if len(params)>=1:
            _vals = re.findall(r'\d+', params[0])
            if len(_vals)>=1:
                id = int(_vals[0])
            if len(params)>=2:
                _vals = re.findall(r'\d+', params[1])
                if len(_vals)>=1:
                    type = int(_vals[0])
    if id>0:
        from app.models import scEquipmentX, scTopic
        if type==0:
            rc = scEquipmentX.query.filter_by(id=id).first()
            if rc:
                rcEquipment = rc
        if type==1:
            rc = scTopic.query.filter_by(id=id).first()
            if rc:
                rcTopic = rc
    resp = {}
    resp['id'] = id
    resp['type'] = type
    resp['rcTopic'] = rcTopic
    resp['rcEquipment'] = rcEquipment
    resp['rcInfor'] = rcInfor
    class TokenGeneratorForm(FlaskForm):
        QUcode = StringField('QRcode string', validators=[DataRequired()], render_kw={'autofocus': True})
        submit = SubmitField('Submit')
    form = TokenGeneratorForm()
    form.QUcode.raw_data = None
    form.QUcode.data = None
    return render_template('QRcode.html', form=form, caption = 'Read QR code', resp = resp)

@sc_blueprint.route('/hscodes', methods=['GET', 'POST'])
def hscodes():
    from app.models import HScode
    data = request.values
    if "hscode_id" in data:
        hscode_id = int(data["hscode_id"])
        _hscode = HScode.query.filter_by(id = hscode_id).first()
        if _hscode:
            _hscode.enable = not _hscode.enable
            try:
                db.session.commit()
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
        return redirect(url_for('sc.hscodes'))
    items = HScode.query.filter_by(enable = True).order_by(HScode.id).all()
    items += HScode.query.filter_by(enable = False).order_by(HScode.id).all()
    return render_template('hscodes.html', caption = 'HS code', items = items)


@sc_blueprint.route('/diary', methods=['GET', 'POST'])
def diary():
    from app.models import scComment
    items = scComment.query.order_by(scComment.id).all()
    return render_template('diary.html', caption = 'diary', items = items)

@sc_blueprint.route('/oauth2', methods=['GET', 'POST'])
def oauth2():
    data = request.values
    return render_template('oauth2.html', caption = 'oauth2', data = data)

@sc_blueprint.route('/docx/',defaults={'pars': ''}, methods=['GET', 'POST'])
@sc_blueprint.route('/docx/<path:pars>', methods=['GET', 'POST'])
def docx(pars):
    params = str(pars).split('/')
    params.reverse()
    id = 0
    type = 0
    if len(params)>=1:
        _vals = re.findall(r'\d+', params[0])
        if len(_vals)>=1:
            id = int(_vals[0])
        if len(params)>=2:
            _vals = re.findall(r'\d+', params[1])
            if len(_vals)>=1:
                type = int(_vals[0])
    import io
    from flask import make_response
    from docxtpl import DocxTemplate, InlineImage
    from docx.shared import Mm
    if type>0:
        import qrcode, io
        qr = qrcode.QRCode()
        _str = 'nothing'
        qr.add_data(_str)
        img = qr.make_image()
        img_byte_arr = io.BytesIO()
        img.save(img_byte_arr, format='PNG')
        doc = DocxTemplate("xdocx/templates/hello.docx")
        myimage = InlineImage(doc, image_descriptor=img_byte_arr, height=Mm(20))
        items = []
        items.append({'key':'x1', 'value':1})
        items.append({'key':'x2', 'value':2})
        context = { 'hello' : "World company" , 'items':items, 'myimage':myimage}
        doc.render(context)
        doc_byte_arr = io.BytesIO()
        doc.save(doc_byte_arr)
        # img.save(img_byte_arr, format='PNG')
        doc_byte_arr = doc_byte_arr.getvalue()
        response = make_response(doc_byte_arr)
        response.headers['Content-Type'] = '"application/vnd.openxmlformats-officedocument.wordprocessingml.document"'
        return response
    data = request.values
    return render_template('docx.html', caption = 'docx', data = data)

@sc_blueprint.route('/xlsx/',defaults={'pars': ''}, methods=['GET', 'POST'])
@sc_blueprint.route('/xlsx/<path:pars>', methods=['GET', 'POST'])
def xlsx(pars):
    params = str(pars).split('/')
    params.reverse()
    id = 0
    type = 0
    if len(params)>=1:
        _vals = re.findall(r'\d+', params[0])
        if len(_vals)>=1:
            id = int(_vals[0])
        if len(params)>=2:
            _vals = re.findall(r'\d+', params[1])
            if len(_vals)>=1:
                type = int(_vals[0])
    import io
    from flask import make_response
    from docxtpl import DocxTemplate, InlineImage
    from docx.shared import Mm
    if type>0:
        from datetime import datetime
        import io
        import xlwt
        from auth.models import User, Department

        users = User.query.all()
        style0 = xlwt.easyxf('font: name Times New Roman, color-index red, bold on;align: wrap true, horiz center, vert center',num_format_str='#,##0.00')
        style1 = xlwt.easyxf('font: name Times New Roman, color-index blue, bold off',num_format_str='#,##0.00')
        style2 = xlwt.easyxf('font: bold off, color black, name Times New Roman;\
                        borders: top_color black, bottom_color black, right_color black, left_color black,\
                                left thin, right thin, top thin, bottom thin;\
                        pattern: pattern solid, fore_color white;')
        wb = xlwt.Workbook()
        ws = wb.add_sheet('Member')
        ws.merge(0, 0, 0, 5)
        ws.write(0, 0, 'Member', style0)
        header = [u'#',u'username',u'email',u'Department',u'Fullname',u'emp code']
        for column, heading in enumerate(header):
            ws.write(2, column, heading, style2)
        
        i = 2
        for user in users:
            print('xxx')
            i +=1
            ws.write(i, 0, user.id, style2)
            ws.write(i, 1, user.username, style2)
            ws.write(i, 2, user.email, style2)
            ws.write(i, 3, user.department.name, style2)
            if user.fullname:
                ws.write(i, 4, user.fullname, style2)
            else:
                ws.write(i, 4, '', style2)
            if user.emp_code:
                ws.write(i, 5, user.emp_code, style2)
            else:
                ws.write(i, 5, '', style2)
        depts = Department.query.all()
        for dept in depts:
            ws = wb.add_sheet(dept.name)

        xlsx_byte_arr = io.BytesIO()
        wb.save(xlsx_byte_arr)
        # writer.save(xlsx_byte_arr)
        # payloads = [payload2, payload1, payload0]
        # writer.render_book2(payloads=payloads)
        # writer.render_sheet(person_info2, 'form2', 1)
        # writer.save(xlsx_byte_arr)
        # img.save(img_byte_arr, format='PNG')
        byte_arr = xlsx_byte_arr.getvalue()
        response = make_response(byte_arr)
        response.headers['Content-Type'] = '"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"'
        return response
    return 'xlsx'

# 
def getReportItems(form, model = 'scRequestForm', sc_request_type_id = None):
    # scRequestForm
    # scEquipmentX

    from app.models import scContact, scRequestType, scUnit, scWarehouse, scProject, scContract, scRequestForm, scEquipmentX
    resp = []
    if 'sc_contact_id' in form and form.sc_contact_id.data!=-1:
        id = form.sc_contact_id.data
        if model == 'scRequestForm':
            resp = scContact.query.filter_by(id = id).first().sc_request_forms
        else:
            resp = scContact.query.filter_by(id = id).first().sc_equipmentxs
    elif 'sc_request_type_id' in form and form.sc_request_type_id.data!=-1:
        id = form.sc_request_type_id.data
        if model == 'scRequestForm':
            resp = scRequestType.query.filter_by(id = id).first().sc_request_forms
        else:
            resp = scRequestType.query.filter_by(id = id).first().sc_equipmentxs
        pass
    elif 'sc_unit_id' in form and form.sc_unit_id.data!=-1:
        id = form.sc_unit_id.data
        if model == 'scRequestForm':
            resp = scUnit.query.filter_by(id = id).first().sc_request_forms
        else:
            resp = scUnit.query.filter_by(id = id).first().sc_equipmentxs
        pass
    elif 'sc_warehouse_id' in form and form.sc_warehouse_id.data!=-1:
        id = form.sc_warehouse_id.data
        if model == 'scRequestForm':
            resp = scWarehouse.query.filter_by(id = id).first().sc_request_forms
        else:
            resp = scWarehouse.query.filter_by(id = id).first().sc_equipmentxs
        pass
    elif 'sc_project_id' in form and form.sc_project_id.data!=-1:
        id = form.sc_project_id.data
        if model == 'scRequestForm':
            resp = scProject.query.filter_by(id = id).first().sc_request_forms
        else:
            resp = scProject.query.filter_by(id = id).first().sc_equipmentxs
    elif 'sc_contract_id' in form and form.sc_contract_id.data!=-1:
        id = form.sc_contract_id.data
        if model == 'scRequestForm':
            resp = scContract.query.filter_by(id = id).first().sc_request_forms
        else:
            resp = scContract.query.filter_by(id = id).first().sc_equipmentxs
    else:
        if model == 'scRequestForm':
            if sc_request_type_id:
                resp = scRequestForm.query.filter(scRequestForm.sc_request_type_id==sc_request_type_id).order_by(scRequestForm.sc_request_type_id.asc(), scRequestForm.id.asc()).all()
            else:
                resp = scRequestForm.query.order_by(scRequestForm.sc_request_type_id.asc(), scRequestForm.id.asc()).all()
        else:
            resp = scEquipmentX.query.order_by(scEquipmentX.id.asc()).all()
    return resp
    pass

# report
@sc_blueprint.route('/report/',defaults={'pars': ''}, methods=['GET', 'POST'])
@sc_blueprint.route('/report/<path:pars>', methods=['GET', 'POST'])
@login_required
def report(pars):

    class EmptyForm(FlaskForm):
        start_date = DateField("Start Date")
        end_date = DateField("End Date")
        sc_contact_id = SelectField('Contact', choices=[], coerce=int, validate_choice=False)
        sc_request_type_id = SelectField('Request Type', choices=[], coerce=int, validate_choice=False)
        sc_unit_id = SelectField('Unit', choices=[], coerce=int, validate_choice=False)
        sc_warehouse_id = SelectField('Warehouse', choices=[], coerce=int, validate_choice=False)
        sc_project_id = SelectField('Project', choices=[], coerce=int, validate_choice=False)
        sc_contract_id = SelectField('Contract', choices=[], coerce=int, validate_choice=False)
        sc_report_id = SelectField('Report type', choices=[], coerce=int, validate_choice=False)
        submit = SubmitField('submit')
    form = EmptyForm()
    from app.models import scContact, scRequestType, scUnit, scWarehouse, scProject, scContract, scRequestForm
    form.sc_contact_id.choices = scContact.get_choice()
    form.sc_request_type_id.choices = scRequestType.get_choice()
    form.sc_unit_id.choices = scUnit.get_choice()
    form.sc_warehouse_id.choices = scWarehouse.get_choice()
    form.sc_project_id.choices = scProject.get_choice()
    form.sc_contract_id.choices = scContract.get_choice()
    form.sc_report_id.choices = [(1,'Theo dõi mượn trả'), (2,'Theo dõi thuê thiết bị'), (3,'Tổng hợp xuất kho'), (4,'Tổng hợp nhập kho'), (5,'Tổng hợp xuất nhập kho')]
    is_bypass = False
    if request.method == 'POST':
        form.validate_on_submit()
        err_fields = []
        for fieldName, errorMessages in form.errors.items():
            err_fields.append(fieldName)
        if err_fields == ['start_date'] or err_fields == ['end_date'] or err_fields == ['end_date', 'start_date'] or err_fields == ['start_date', 'end_date']:
            is_bypass = True

    if form.validate_on_submit() or is_bypass:
        # t_msg = 'success!!!'
        # flash(t_msg)
        from datetime import datetime
        import io
        from flask import make_response
        import xlwt
        from app.models import scContact, scUnit, scRequestFormItem, scEquipmentX
        import uuid

        
        style0 = xlwt.easyxf('font: name Times New Roman, color-index red, bold on;align: wrap true, horiz center, vert center',num_format_str='#,##0.00')
        style1 = xlwt.easyxf('font: name Times New Roman, color-index blue, bold off',num_format_str='#,##0.00')
        style2 = xlwt.easyxf('font: bold off, color black, name Times New Roman;\
                        borders: top_color black, bottom_color black, right_color black, left_color black,\
                                left thin, right thin, top thin, bottom thin;\
                        pattern: pattern solid, fore_color white;')
        style3 = xlwt.easyxf('font: bold off, color black, name Times New Roman;\
                        borders: top_color black, bottom_color black, right_color black, left_color black,\
                                left thin, right thin, top thin, bottom thin;\
                        pattern: pattern solid, fore_color white;',num_format_str='dd-mm-yyyyy')
        style4 = xlwt.easyxf('font: bold off, color red, name Times New Roman;\
                        borders: top_color red, bottom_color red, right_color red, left_color red,\
                                left thin, right thin, top thin, bottom thin;\
                        pattern: pattern solid, fore_color white;',num_format_str='dd-mm-yyyyy')
        # style3 = xlwt.easyxf('font: name Times New Roman, color-index red, bold on;align: wrap true, horiz center, vert center',num_format_str='dd-mm-yyyyy')
        
        wb = xlwt.Workbook()
        
        # STT	
        # Tên vật tư, dụng cụ sản phẩm, hàng hóa	
        # Kí mã hiệu	
        # Serial Number	
        # Số lượng nhập	
        # Đơn vị tính	
        # Hãng sản xuất	
        # Xuất xứ	
        # Tình trạng khi mượn	
        # Ngày giờ mượn	
        # Mục đích mượn	
        # Chữ ký người mượn	
        # Ngày giờ trả 	
        # Tình trạng khi trả	
        # Chữ ký người trả	
        # Ghi chú
        # wb = xlwt.Workbook()
        
        header = []
        header.append(u'#')
        header.append(u'Kho')
        header.append(u'Tên vật tư, dụng cụ sản phẩm, hàng hóa')
        header.append(u'Kí mã hiệu')
        header.append(u'Serial Number')
        header.append(u'Số lượng nhập')
        header.append(u'Đơn vị tính')
        header.append(u'Hãng sản xuất')
        header.append(u'Xuất xứ')
        header.append(u'Tình trạng khi mượn')
        header.append(u'Ngày giờ mượn')
        header.append(u'Mục đích mượn') # 10
        header.append(u'Số lượng mượn') # 11
        header.append(u'Số lượng đã trả') # 12
        header.append(u'Còn lại') # 13
        header.append(u'Chữ ký người mượn') # 14
        header.append(u'Ngày giờ trả') # 15
        header.append(u'Tình trạng khi trả') # 16
        header.append(u'Chữ ký người trả') # 17
        header.append(u'Người mượn') # 18
        header.append(u'Đơn vị') # 19
        header.append(u'Dự án') # 20
        header.append(u'Mã PYC') # 21
        header.append(u'Mã PXK') # 22
        header.append(u'Mã PNK') # 23
        header.append(u'Ngày hẹn trả') # 24
        header.append(u'Ghi chú') # 25
        ws = wb.add_sheet('Theo dõi mượn trả')
        ws.merge(0, 0, 0, len(header)-1)
        ws.write(0, 0, 'Theo dõi hàng hoá mượn trả', style0)
        for column, heading in enumerate(header):
            ws.write(2, column, heading, style2)
        # o_items = scRequestForm.query.order_by(scRequestForm.id.asc()).all()
        o_items = getReportItems(form=form, model='scRequestForm')
        i = 2
        i_step = 0
        for iyc in o_items:
            for o_item in iyc.sc_request_form_items:
                is_go = False
                is_project = False
                if o_item.scWarehouseInOutcode:
                    if o_item.scWarehouseInOutcode.islock:
                        if o_item.return_enable:
                            is_go = True
                            pass
                        elif o_item.scRequestForm.sc_project:
                            if o_item.scRequestForm.sc_project.return_enable:
                                is_project = True
                                is_go = True
                                pass
                if is_go:
                    i +=1
                    i_step +=1
                    j=0
                    ws.write(i, j, i_step, style2)
                    j+=1
                    ws.write(i, j, o_item.scRequestForm.sc_warehouse.name, style2)
                    j+=1
                    ws.write(i, j, o_item.label, style2)
                    j+=1
                    ws.write(i, j, o_item.pn_model, style2)
                    j+=1
                    ws.write(i, j, o_item.sn, style2)
                    j+=1
                    ws.write(i, j, o_item.sc_equipmentx.quantity_input if o_item.sc_equipmentx else 0, style2)
                    j+=1
                    ws.write(i, j, o_item.sc_caculation_unit.name if o_item.sc_caculation_unit else 'N/A', style2)
                    j+=1
                    ws.write(i, j, o_item.manufacture, style2)
                    j+=1
                    ws.write(i, j, o_item.oc, style2)
                    j+=1
                    ws.write(i, j, o_item.sc_equipmentx_status.name, style2)
                    j+=1
                    ws.write(i, j, o_item.scRequestForm.request_date, style3)
                    j+=1
                    ws.write(i, j, o_item.scRequestForm.note, style2)
                    j+=1
                    ws.write(i, j, o_item.quantity+o_item.quantity_return, style2)
                    j+=1
                    ws.write(i, j, o_item.quantity_return, style2)
                    j+=1
                    ws.write(i, j, o_item.quantity, style2)
                    j+=1
                    ws.write(i, j, '', style2)
                    j+=1
                    ws.write(i, j, o_item.returned_date, style3)
                    j+=1
                    ws.write(i, j, o_item.note, style2)
                    j+=1
                    ws.write(i, j, '', style2)
                    j+=1
                    ws.write(i, j, o_item.scRequestForm.sc_contact.fullname, style2)
                    j+=1
                    ws.write(i, j, o_item.scRequestForm.sc_unit.name, style2)
                    j+=1
                    if o_item.scRequestForm.sc_project:
                        ws.write(i, j, o_item.scRequestForm.sc_project.name, style2)
                    else:
                        ws.write(i, j, '', style2)
                    j+=1
                    ws.write(i, j, o_item.scRequestForm.code, style2)
                    j+=1
                    ws.write(i, j, o_item.scWarehouseInOutcode.code, style2)
                    if o_item.returned:
                        if not o_item.code_return:
                            from libs.cloudCameras.functions import getCode
                            _code = getCode('PNK')
                            o_item.code_return = 'PNK_{}'.format(str(_code).zfill(8))
                            db.session.commit()
                    j+=1
                    ws.write(i, j, o_item.code_return, style2)
                    isred = False
                    if not o_item.returned and o_item.return_date:
                        now  = datetime.now()  
                        duration = now - o_item.return_date
                        duration_in_s = duration.total_seconds() 
                        if duration_in_s <3600*72:
                            isred = True
                        pass
                    j+=1
                    if isred:
                        ws.write(i, j, o_item.return_date, style4)
                    else:
                        ws.write(i, j, o_item.return_date, style3)
                    j+=1
                    ws.write(i, j, '', style2)

                pass
        
        # xuất nhập kho
        # STT	Tên vật tư, dụng cụ sản phẩm, hàng hóa	Kí mã hiệu	Serial Number	Số lượng nhập	Đơn vị tính	Hãng sản xuất	Xuất xứ	Tình trạng	
        # Số Thùng	Vị trí	Tồn đầu kỳ	Phiếu nhập	Số lượng xuất	Phiếu xuất	Ghi chú	Tồn cuối kỳ

        header = []
        header.append(u'#') # 0
        header.append(u'Kho') # 1
        header.append(u'Tên vật tư, dụng cụ sản phẩm, hàng hóa') # 2
        header.append(u'Kí mã hiệu') # 3
        header.append(u'Serial Number') # 4
        header.append(u'Số lượng nhập') # 5
        header.append(u'Đơn vị tính') # 6
        header.append(u'Hãng sản xuất') # 7
        header.append(u'Xuất xứ') # 8
        header.append(u'Tình trạng') # 9
        header.append(u'ví trí thùng') # 10 số thùng
        header.append(u'vị trí') # 11 vị trí
        header.append(u'Tồn đầu kỳ') # 12 -> tồn đầu kỳ
        header.append(u'Số phiếu nhập') # 13 -> phiếu nhập
        header.append(u'Số lượng nhập') # 14 số lượng nhập
        header.append(u'Số phiếu xuất') # 15 phiếu xuất
        header.append(u'Số lượng xuất') # 16 số lượng xuất
        header.append(u'Tồn cuối kỳ') # 17 tồn cuối kỳ
        header.append(u'Người thực hiện') # 19
        header.append(u'Đơn vị') # 20
        header.append(u'Dự án') # 21
        header.append(u'Ngày hẹn trả') # 25
        header.append(u'Ghi chú') # 26
        ws = wb.add_sheet('Xuất kho')
        ws.merge(0, 0, 0, len(header)-1)
        ws.write(0, 0, 'Theo dõi hàng hoá xuất kho', style0)
        for column, heading in enumerate(header):
            ws.write(2, column, heading, style2)
        # o_items = scRequestForm.query.filter(scRequestForm.sc_request_type_id==1).order_by(scRequestForm.sc_request_type_id.asc(), scRequestForm.id.asc()).all()
        o_items = getReportItems(form=form, model='scRequestForm', sc_request_type_id=1)
        i = 2
        i_step = 0
        for iyc in o_items:
            for o_item in iyc.sc_request_form_items:
                is_go = False
                is_project = False
                if o_item.scWarehouseInOutcode:
                    if o_item.scWarehouseInOutcode.islock:
                        is_go = True
                        if o_item.return_enable:
                            is_go = True
                            pass
                        elif o_item.scRequestForm.sc_project:
                            if o_item.scRequestForm.sc_project.return_enable:
                                is_project = True
                                is_go = True
                                pass
                    if is_go:
                        i +=1
                        i_step +=1
                        j=0
                        ws.write(i, j, i_step, style2)
                        j+=1
                        ws.write(i, j, o_item.scRequestForm.sc_warehouse.name, style2)
                        j+=1
                        ws.write(i, j, o_item.label, style2)
                        j+=1
                        ws.write(i, j, o_item.pn_model, style2)
                        j+=1
                        ws.write(i, j, o_item.sn, style2)
                        j+=1
                        ws.write(i, j, o_item.sc_equipmentx.quantity_input if o_item.sc_equipmentx else 0, style2)
                        j+=1
                        ws.write(i, j, o_item.sc_caculation_unit.name if o_item.sc_caculation_unit else 'N/A', style2)
                        j+=1
                        ws.write(i, j, o_item.manufacture, style2)
                        j+=1
                        ws.write(i, j, o_item.oc, style2)
                        j+=1
                        ws.write(i, j, o_item.sc_equipmentx_status.name if o_item.sc_equipmentx_status else 'N/A', style2)
                        j+=1
                        ws.write(i, j, o_item.sc_equipmentx.position if o_item.sc_equipmentx else '', style3)
                        j+=1
                        ws.write(i, j, o_item.sc_equipmentx.rack if o_item.sc_equipmentx else '', style2)
                        j+=1
                        ws.write(i, j, o_item.sc_equipmentx.quantity_input if o_item.sc_equipmentx else 0, style2)
                        if iyc.sc_request_type_id==1:
                            j+=1
                            ws.write(i, j, '', style2)
                            j+=1
                            ws.write(i, j, '', style2)
                            j+=1
                            ws.write(i, j, o_item.scWarehouseInOutcode.code, style2)
                            j+=1
                            ws.write(i, j, o_item.quantity, style2)
                        else:
                            j+=1
                            ws.write(i, j, o_item.scWarehouseInOutcode.code, style2)
                            j+=1
                            ws.write(i, j, o_item.quantity, style2)
                            j+=1
                            ws.write(i, j, '', style2)
                            j+=1
                            ws.write(i, j, '', style2)
                        j+=1
                        ws.write(i, j, o_item.sc_equipmentx.quantity if o_item.sc_equipmentx else 0, style2)
                        j+=1
                        ws.write(i, j, o_item.scRequestForm.sc_contact.fullname, style2)
                        j+=1
                        ws.write(i, j, o_item.scRequestForm.sc_unit.name, style2)
                        j+=1
                        if o_item.scRequestForm.sc_project:
                            ws.write(i, j, o_item.scRequestForm.sc_project.name, style2)
                        else:
                            ws.write(i, j, '', style2)
                        isred = False
                        if not o_item.returned and o_item.return_date:
                            now  = datetime.now()  
                            duration = now - o_item.return_date
                            duration_in_s = duration.total_seconds() 
                            if duration_in_s <3600*72:
                                isred = True
                            pass
                        j+=1
                        if isred:
                            ws.write(i, j, o_item.return_date, style4)
                        else:
                            ws.write(i, j, o_item.return_date, style3)
                        j+=1
                        ws.write(i, j, o_item.note, style2)
                    pass

        header = []
        header.append(u'#') # 0
        header.append(u'Kho') # 1
        header.append(u'Tên vật tư, dụng cụ sản phẩm, hàng hóa') # 2
        header.append(u'Kí mã hiệu') # 3
        header.append(u'Serial Number') # 4
        header.append(u'Số lượng nhập') # 5
        header.append(u'Đơn vị tính') # 6
        header.append(u'Hãng sản xuất') # 7
        header.append(u'Xuất xứ') # 8
        header.append(u'Tình trạng') # 9
        header.append(u'ví trí thùng') # 10 số thùng
        header.append(u'vị trí') # 11 vị trí
        header.append(u'Tồn đầu kỳ') # 12 -> tồn đầu kỳ
        header.append(u'Số phiếu nhập') # 13 -> phiếu nhập
        header.append(u'Số lượng nhập') # 14 số lượng nhập
        header.append(u'Số phiếu xuất') # 15 phiếu xuất
        header.append(u'Số lượng xuất') # 16 số lượng xuất
        header.append(u'Tồn cuối kỳ') # 17 tồn cuối kỳ
        header.append(u'Người thực hiện') # 19
        header.append(u'Đơn vị') # 20
        header.append(u'Dự án') # 21
        header.append(u'Ngày hẹn trả') # 25
        header.append(u'Ghi chú') # 26
        ws = wb.add_sheet('Nhập kho')
        ws.merge(0, 0, 0, len(header)-1)
        ws.write(0, 0, 'Theo dõi hàng hoá nhập kho', style0)
        for column, heading in enumerate(header):
            ws.write(2, column, heading, style2)
        # o_items = scRequestForm.query.filter(scRequestForm.sc_request_type_id==2).order_by(scRequestForm.sc_request_type_id.asc(), scRequestForm.id.asc()).all()
        o_items = getReportItems(form=form, model='scRequestForm', sc_request_type_id=2)
        i = 2
        i_step = 0
        for iyc in o_items:
            for o_item in iyc.sc_request_form_items:
                is_go = False
                is_project = False
                if o_item.scWarehouseInOutcode:
                    if o_item.scWarehouseInOutcode.islock:
                        is_go = True
                        if o_item.return_enable:
                            is_go = True
                            pass
                        elif o_item.scRequestForm.sc_project:
                            if o_item.scRequestForm.sc_project.return_enable:
                                is_project = True
                                is_go = True
                                pass
                    if is_go:
                        i +=1
                        i_step +=1
                        j=0
                        ws.write(i, j, i_step, style2)
                        j+=1
                        ws.write(i, j, o_item.scRequestForm.sc_warehouse.name, style2)
                        j+=1
                        ws.write(i, j, o_item.label, style2)
                        j+=1
                        ws.write(i, j, o_item.pn_model, style2)
                        j+=1
                        ws.write(i, j, o_item.sn, style2)
                        j+=1
                        ws.write(i, j, o_item.sc_equipmentx.quantity_input if o_item.sc_equipmentx else 0, style2)
                        j+=1
                        ws.write(i, j, o_item.sc_caculation_unit.name if o_item.sc_caculation_unit else 'N/A', style2)
                        j+=1
                        ws.write(i, j, o_item.manufacture, style2)
                        j+=1
                        ws.write(i, j, o_item.oc, style2)
                        j+=1
                        ws.write(i, j, o_item.sc_equipmentx_status.name if o_item.sc_equipmentx_status else 'N/A', style2)
                        j+=1
                        ws.write(i, j, o_item.sc_equipmentx.position if o_item.sc_equipmentx else '', style3)
                        j+=1
                        ws.write(i, j, o_item.sc_equipmentx.rack if o_item.sc_equipmentx else '', style2)
                        j+=1
                        ws.write(i, j, o_item.sc_equipmentx.quantity_input if o_item.sc_equipmentx else 0, style2)
                        if iyc.sc_request_type_id==1:
                            j+=1
                            ws.write(i, j, '', style2)
                            j+=1
                            ws.write(i, j, '', style2)
                            j+=1
                            ws.write(i, j, o_item.scWarehouseInOutcode.code, style2)
                            j+=1
                            ws.write(i, j, o_item.quantity, style2)
                        else:
                            j+=1
                            ws.write(i, j, o_item.scWarehouseInOutcode.code, style2)
                            j+=1
                            ws.write(i, j, o_item.quantity, style2)
                            j+=1
                            ws.write(i, j, '', style2)
                            j+=1
                            ws.write(i, j, '', style2)
                        j+=1
                        ws.write(i, j, o_item.sc_equipmentx.quantity if o_item.sc_equipmentx else 0, style2)
                        j+=1
                        ws.write(i, j, o_item.scRequestForm.sc_contact.fullname, style2)
                        j+=1
                        ws.write(i, j, o_item.scRequestForm.sc_unit.name, style2)
                        j+=1
                        if o_item.scRequestForm.sc_project:
                            ws.write(i, j, o_item.scRequestForm.sc_project.name, style2)
                        else:
                            ws.write(i, j, '', style2)
                        isred = False
                        if not o_item.returned and o_item.return_date:
                            now  = datetime.now()  
                            duration = now - o_item.return_date
                            duration_in_s = duration.total_seconds() 
                            if duration_in_s <3600*72:
                                isred = True
                            pass
                        j+=1
                        if isred:
                            ws.write(i, j, o_item.return_date, style4)
                        else:
                            ws.write(i, j, o_item.return_date, style3)
                        j+=1
                        ws.write(i, j, o_item.note, style2)
                    pass

        header = []
        header.append(u'#') # 0
        header.append(u'Kho') # 1
        header.append(u'Tên vật tư, dụng cụ sản phẩm, hàng hóa') # 2
        header.append(u'Kí mã hiệu') # 3
        header.append(u'Serial Number') # 4
        header.append(u'Số lượng nhập') # 5
        header.append(u'Đơn vị tính') # 6
        header.append(u'Hãng sản xuất') # 7
        header.append(u'Xuất xứ') # 8
        header.append(u'Tình trạng') # 9
        header.append(u'ví trí thùng') # 10 số thùng
        header.append(u'vị trí') # 11 vị trí
        header.append(u'Tồn đầu kỳ') # 12 -> tồn đầu kỳ
        header.append(u'Số phiếu nhập') # 13 -> phiếu nhập
        header.append(u'Số lượng nhập') # 14 số lượng nhập
        header.append(u'Số phiếu xuất') # 15 phiếu xuất
        header.append(u'Số lượng xuất') # 16 số lượng xuất
        header.append(u'Tồn cuối kỳ') # 17 tồn cuối kỳ
        header.append(u'Người thực hiện') # 19
        header.append(u'Đơn vị') # 20
        header.append(u'Dự án') # 21
        header.append(u'Ngày hẹn trả') # 25
        header.append(u'Ghi chú') # 26
        ws = wb.add_sheet('Xuất nhập kho')
        ws.merge(0, 0, 0, len(header)-1)
        ws.write(0, 0, 'Theo dõi hàng hoá xuất nhập kho', style0)
        for column, heading in enumerate(header):
            ws.write(2, column, heading, style2)
        # o_items = scRequestForm.query.order_by(scRequestForm.sc_request_type_id.asc(), scRequestForm.id.asc()).all()
        o_items = getReportItems(form=form, model='scRequestForm')
        i = 2
        i_step = 0
        for iyc in o_items:
            for o_item in iyc.sc_request_form_items:
                is_go = False
                is_project = False
                if o_item.scWarehouseInOutcode:
                    if o_item.scWarehouseInOutcode.islock:
                        is_go = True
                        if o_item.return_enable:
                            is_go = True
                            pass
                        elif o_item.scRequestForm.sc_project:
                            if o_item.scRequestForm.sc_project.return_enable:
                                is_project = True
                                is_go = True
                                pass
                    if is_go:
                        i +=1
                        i_step +=1
                        j=0
                        ws.write(i, j, i_step, style2)
                        j+=1
                        ws.write(i, j, o_item.scRequestForm.sc_warehouse.name, style2)
                        j+=1
                        ws.write(i, j, o_item.label, style2)
                        j+=1
                        ws.write(i, j, o_item.pn_model, style2)
                        j+=1
                        ws.write(i, j, o_item.sn, style2)
                        j+=1
                        ws.write(i, j, o_item.sc_equipmentx.quantity_input if o_item.sc_equipmentx else 0, style2)
                        j+=1
                        ws.write(i, j, o_item.sc_caculation_unit.name if o_item.sc_caculation_unit else 'N/A', style2)
                        j+=1
                        ws.write(i, j, o_item.manufacture, style2)
                        j+=1
                        ws.write(i, j, o_item.oc, style2)
                        j+=1
                        ws.write(i, j, o_item.sc_equipmentx_status.name if o_item.sc_equipmentx_status else 'N/A', style2)
                        j+=1
                        ws.write(i, j, o_item.sc_equipmentx.position if o_item.sc_equipmentx else '', style3)
                        j+=1
                        ws.write(i, j, o_item.sc_equipmentx.rack if o_item.sc_equipmentx else '', style2)
                        j+=1
                        ws.write(i, j, o_item.sc_equipmentx.quantity_input if o_item.sc_equipmentx else 0, style2)
                        if iyc.sc_request_type_id==1:
                            j+=1
                            ws.write(i, j, '', style2)
                            j+=1
                            ws.write(i, j, '', style2)
                            j+=1
                            ws.write(i, j, o_item.scWarehouseInOutcode.code, style2)
                            j+=1
                            ws.write(i, j, o_item.quantity, style2)
                        else:
                            j+=1
                            ws.write(i, j, o_item.scWarehouseInOutcode.code, style2)
                            j+=1
                            ws.write(i, j, o_item.quantity, style2)
                            j+=1
                            ws.write(i, j, '', style2)
                            j+=1
                            ws.write(i, j, '', style2)
                        j+=1
                        ws.write(i, j, o_item.sc_equipmentx.quantity if o_item.sc_equipmentx else 0, style2)
                        j+=1
                        ws.write(i, j, o_item.scRequestForm.sc_contact.fullname, style2)
                        j+=1
                        ws.write(i, j, o_item.scRequestForm.sc_unit.name, style2)
                        j+=1
                        if o_item.scRequestForm.sc_project:
                            ws.write(i, j, o_item.scRequestForm.sc_project.name, style2)
                        else:
                            ws.write(i, j, '', style2)
                        isred = False
                        if not o_item.returned and o_item.return_date:
                            now  = datetime.now()  
                            duration = now - o_item.return_date
                            duration_in_s = duration.total_seconds() 
                            if duration_in_s <3600*72:
                                isred = True
                            pass
                        j+=1
                        if isred:
                            ws.write(i, j, o_item.return_date, style4)
                        else:
                            ws.write(i, j, o_item.return_date, style3)
                        j+=1
                        ws.write(i, j, o_item.note, style2)
                    pass

        header = []
        header.append(u'#') # 0
        header.append(u'Kho') # 1
        header.append(u'Tên vật tư, dụng cụ sản phẩm, hàng hóa') # 2
        header.append(u'Kí mã hiệu') # 3
        header.append(u'Serial Number') # 4
        header.append(u'Số lượng nhập') # 5
        header.append(u'Đơn vị tính') # 6
        header.append(u'Hãng sản xuất') # 7
        header.append(u'Xuất xứ') # 8
        header.append(u'Tình trạng') # 9
        header.append(u'ví trí thùng') # 10 số thùng
        header.append(u'vị trí') # 11 vị trí
        header.append(u'Tồn đầu kỳ') # 12 -> tồn đầu kỳ
        header.append(u'Số phiếu nhập') # 13 -> phiếu nhập
        header.append(u'Số lượng nhập') # 14 số lượng nhập
        header.append(u'Số phiếu xuất') # 15 phiếu xuất
        header.append(u'Số lượng xuất') # 16 số lượng xuất
        header.append(u'Tồn cuối kỳ') # 17 tồn cuối kỳ
        header.append(u'Người thực hiện') # 19
        header.append(u'Đơn vị') # 20
        header.append(u'Dự án') # 21
        header.append(u'Ngày hẹn trả') # 25
        header.append(u'Ghi chú') # 26
        ws = wb.add_sheet('Theo dõi kho')
        ws.merge(0, 0, 0, len(header)-1)
        ws.write(0, 0, 'Theo dõi hàng hoá kho', style0)
        for column, heading in enumerate(header):
            ws.write(2, column, heading, style2)
        # o_items = scEquipmentX.query.order_by(scEquipmentX.id.asc()).all()
        o_items = getReportItems(form=form, model='scEquipmentX')
        i = 2
        i_step = 0
        for _item in o_items:
            i +=1
            i_step +=1
            j=0
            ws.write(i, j, i_step, style2)
            j+=1
            ws.write(i, j, _item.sc_warehouse.name if _item.sc_warehouse else 'N/A', style2)
            j+=1
            ws.write(i, j, _item.label, style2)
            j+=1
            ws.write(i, j, _item.pn_model, style2)
            j+=1
            ws.write(i, j, _item.sn, style2)
            j+=1
            ws.write(i, j, _item.quantity_input, style2)
            j+=1
            ws.write(i, j, _item.sc_caculation_unit.name if _item.sc_caculation_unit else 'N/A', style2)
            j+=1
            ws.write(i, j, _item.manufacture, style2)
            j+=1
            ws.write(i, j, _item.oc, style2)
            j+=1
            ws.write(i, j, _item.sc_equipmentx_status.name if _item.sc_equipmentx_status else 'N/A', style2)
            j+=1
            ws.write(i, j, _item.position, style3)
            j+=1
            ws.write(i, j, _item.rack, style2)
            j+=1
            ws.write(i, j, _item.quantity_input, style2)
            j+=1
            ws.write(i, j, '', style2)
            j+=1
            ws.write(i, j, '', style2)
            j+=1
            ws.write(i, j, '', style2)
            j+=1
            ws.write(i, j, '', style2)
            j+=1
            ws.write(i, j, _item.quantity, style2)
            j+=1
            ws.write(i, j, _item.sc_contact.fullname if _item.sc_contact else '', style2)
            j+=1
            ws.write(i, j, _item.sc_unit.name if _item.sc_unit else '', style2)
            j+=1
            if _item.sc_project:
                ws.write(i, j, _item.sc_project.name, style2)
            else:
                ws.write(i, j, '', style2)
            j+=1
            ws.write(i, j, '', style2)
            j+=1
            ws.write(i, j, o_item.note, style2)
            for o_item in _item.scRequestFormItems:
                is_go = False
                is_project = False
                if o_item.scWarehouseInOutcode:
                    if o_item.scWarehouseInOutcode.islock:
                        is_go = True
                        if o_item.return_enable:
                            is_go = True
                            pass
                        elif o_item.scRequestForm.sc_project:
                            if o_item.scRequestForm.sc_project.return_enable:
                                is_project = True
                                is_go = True
                                pass
                    if is_go:
                        i +=1
                        i_step +=1
                        j=0
                        ws.write(i, j, i_step, style2)
                        j+=1
                        ws.write(i, j, o_item.scRequestForm.sc_warehouse.name, style2)
                        j+=1
                        ws.write(i, j, o_item.label, style2)
                        j+=1
                        ws.write(i, j, o_item.pn_model, style2)
                        j+=1
                        ws.write(i, j, o_item.sn, style2)
                        j+=1
                        ws.write(i, j, o_item.sc_equipmentx.quantity_input if o_item.sc_equipmentx else 0, style2)
                        j+=1
                        ws.write(i, j, o_item.sc_caculation_unit.name if o_item.sc_caculation_unit else 'N/A', style2)
                        j+=1
                        ws.write(i, j, o_item.manufacture, style2)
                        j+=1
                        ws.write(i, j, o_item.oc, style2)
                        j+=1
                        ws.write(i, j, o_item.sc_equipmentx_status.name if o_item.sc_equipmentx_status else 'N/A', style2)
                        j+=1
                        ws.write(i, j, o_item.sc_equipmentx.position if o_item.sc_equipmentx else '', style3)
                        j+=1
                        ws.write(i, j, o_item.sc_equipmentx.rack if o_item.sc_equipmentx else '', style2)
                        j+=1
                        ws.write(i, j, o_item.sc_equipmentx.quantity_input if o_item.sc_equipmentx else 0, style2)
                        if iyc.sc_request_type_id==1:
                            j+=1
                            ws.write(i, j, '', style2)
                            j+=1
                            ws.write(i, j, '', style2)
                            j+=1
                            ws.write(i, j, o_item.scWarehouseInOutcode.code, style2)
                            j+=1
                            ws.write(i, j, o_item.quantity, style2)
                        else:
                            j+=1
                            ws.write(i, j, o_item.scWarehouseInOutcode.code, style2)
                            j+=1
                            ws.write(i, j, o_item.quantity, style2)
                            j+=1
                            ws.write(i, j, '', style2)
                            j+=1
                            ws.write(i, j, '', style2)
                        j+=1
                        ws.write(i, j, o_item.sc_equipmentx.quantity if o_item.sc_equipmentx else 0, style2)
                        j+=1
                        ws.write(i, j, o_item.scRequestForm.sc_contact.fullname, style2)
                        j+=1
                        ws.write(i, j, o_item.scRequestForm.sc_unit.name, style2)
                        j+=1
                        if o_item.scRequestForm.sc_project:
                            ws.write(i, j, o_item.scRequestForm.sc_project.name, style2)
                        else:
                            ws.write(i, j, '', style2)
                        isred = False
                        if not o_item.returned and o_item.return_date:
                            now  = datetime.now()  
                            duration = now - o_item.return_date
                            duration_in_s = duration.total_seconds() 
                            if duration_in_s <3600*72:
                                isred = True
                            pass
                        j+=1
                        if isred:
                            ws.write(i, j, o_item.return_date, style4)
                        else:
                            ws.write(i, j, o_item.return_date, style3)
                        j+=1
                        ws.write(i, j, o_item.note, style2)
                    pass

        scContacts = scContact.query.all()
        ws = wb.add_sheet('Member(s)')
        ws.merge(0, 0, 0, 4)
        ws.write(0, 0, 'Member', style0)
        header = [u'#',u'Fullname',u'email',u'phone', u'Department']
        for column, heading in enumerate(header):
            ws.write(2, column, heading, style2)
        i = 2
        for item in scContacts:
            if item.sc_unit:
                i +=1
                ws.write(i, 0, item.id, style2)
                ws.write(i, 1, item.fullname, style2)
                ws.write(i, 2, item.email, style2)
                ws.write(i, 3, item.phone, style2)
                ws.write(i, 4, item.sc_unit.name, style2)

        xlsx_byte_arr = io.BytesIO()
        wb.save(xlsx_byte_arr)
        byte_arr = xlsx_byte_arr.getvalue()
        response = make_response(byte_arr)
        response.headers['Content-Type'] = "application/msexcel"
        response.headers["Content-Disposition"] = "attachment; filename=inventory_report_{}.xls".format(uuid.uuid4())
        return response
        pass
    else:
        if request.method == 'POST':
            form.validate_on_submit()
            err_fields = {}
            for fieldName, errorMessages in form.errors.items():
                err_fields[fieldName] = errorMessages
            if len(err_fields)>0:
                t_msg = str(err_fields)
                flash(t_msg)
    return render_template('sc_report.html', form=form, caption = 'Seacom Report')

# -------------------------------------------------------------------------------
# Antenna Usage Reports
# -------------------------------------------------------------------------------
@sc_blueprint.route('/antenna_reports', methods=['GET'])
@login_required
def antenna_reports():
    """List all generated antenna usage reports"""
    import glob
    from libs.reports import ANTENNA_REPORTS_DIR, ensure_reports_directory
    
    ensure_reports_directory()
    
    # Get all Excel reports
    report_files = glob.glob(os.path.join(ANTENNA_REPORTS_DIR, '*.xlsx'))
    
    reports = []
    for filepath in report_files:
        filename = os.path.basename(filepath)
        file_stat = os.stat(filepath)
        from datetime import datetime
        reports.append({
            'filename': filename,
            'size': file_stat.st_size,
            'created': datetime.fromtimestamp(file_stat.st_ctime).strftime('%Y-%m-%d %H:%M:%S'),
            'modified': datetime.fromtimestamp(file_stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
        })
    
    # Sort by created date (newest first)
    reports.sort(key=lambda x: x['modified'], reverse=True)
    
    return render_template('sc_antenna_reports.html', 
                         reports=reports,
                         caption='Antenna Usage Reports')

@sc_blueprint.route('/antenna_reports/download/<filename>', methods=['GET'])
@login_required
def antenna_report_download(filename):
    """Download a specific antenna usage report"""
    from libs.reports import ANTENNA_REPORTS_DIR
    
    # Security: Only allow .xlsx files
    if not filename.endswith('.xlsx'):
        flash('Invalid file type', 'danger')
        return redirect(url_for('sc.antenna_reports'))
    
    # Security: Prevent directory traversal
    if '..' in filename or '/' in filename or '\\' in filename:
        flash('Invalid filename', 'danger')
        return redirect(url_for('sc.antenna_reports'))
    
    filepath = os.path.join(ANTENNA_REPORTS_DIR, filename)
    
    if not os.path.exists(filepath):
        flash('Report file not found', 'danger')
        return redirect(url_for('sc.antenna_reports'))
    
    return send_file(filepath, 
                    as_attachment=True, 
                    download_name=filename,
                    mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

@sc_blueprint.route('/antenna_reports/generate', methods=['POST'])
@login_required
def antenna_report_generate():
    """Manually generate antenna usage report"""
    from libs.reports.antenna_usage_report import AntennaUsageReportService
    from datetime import datetime
    
    try:
        # Get optional date parameters
        week_start_str = request.form.get('week_start', None)
        
        week_start = None
        if week_start_str:
            try:
                week_start = datetime.strptime(week_start_str, '%Y-%m-%d')
            except:
                flash('Invalid date format. Use YYYY-MM-DD', 'danger')
                return redirect(url_for('sc.antenna_reports'))
        
        # Generate report
        service = AntennaUsageReportService()
        filepath = service.generate_weekly_report(week_start)
        
        filename = os.path.basename(filepath)
        flash(f'Report generated successfully: {filename}', 'success')
        
    except Exception as e:
        flash(f'Error generating report: {str(e)}', 'danger')
        app.logger.error(f'Antenna report generation error: {e}', exc_info=True)
    
    return redirect(url_for('sc.antenna_reports'))
