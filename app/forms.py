from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, TextAreaField, SelectField
from wtforms.validators import ValidationError, DataRequired, Email, EqualTo, Length, Regexp
from flask_wtf.file import FileField, FileAllowed, FileRequired
from auth.models import User

class EmptyForm(FlaskForm):
    submit = SubmitField('Submit')
    
class EmptyForm1(FlaskForm):
    username = StringField('test', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Length(1, 64), Email()])
    submit = SubmitField('Submit')

class PunchInOut(FlaskForm):
    IN = SubmitField(label='IN')
    OUT = SubmitField(label='OUT')
    PING = SubmitField(label='PING')

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Sign In')

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(),Length(1, 64), Regexp('^[A-Za-z][A-Za-z0-9_.]*$', 0,
        'Usernames must have only letters, numbers, dots or underscores')])
    email = StringField('Email', validators=[DataRequired(), Length(1, 64), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=4, max=20)])
    password2 = PasswordField(
        'Repeat Password', validators=[DataRequired(), EqualTo('password',message='Passwords must match.')])
    department_id = SelectField('Department', choices=[], coerce=int)
    image = FileField('Image for avatar', validators=[
        FileAllowed(['jpg', 'png'], 'The file format should be .jpg or .png.')
    ])

    submit = SubmitField('Register')

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user is not None:
            raise ValidationError('Please use a different username.')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user is not None:
            raise ValidationError('Please use a different email address.')

class EditProfileForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    image = FileField('Image for avatar', validators=[
        FileAllowed(['jpg', 'png', 'jpeg'], 'The file format should be .jpg or .png.')
    ])
    about_me = TextAreaField('About me', validators=[Length(min=0, max=140)])
    submit = SubmitField('Submit')
    def __init__(self, original_username, *args, **kwargs):
        super(EditProfileForm, self).__init__(*args, **kwargs)
        self.original_username = original_username

    def validate_username(self, username):
        if username.data != self.original_username:
            user = User.query.filter_by(username=self.username.data).first()
            if user is not None:
                raise ValidationError('Please use a different username.')

class PostForm(FlaskForm):
    post = TextAreaField('Say something', validators=[DataRequired(), Length(min=1, max=140)])
    submit = SubmitField('Submit')       

class CommentForm(FlaskForm):
    body = StringField('', validators=[DataRequired()])
    submit = SubmitField('Submit') 

class ResetPasswordRequestForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    submit = SubmitField('Request Password Reset')

class ResetPasswordForm(FlaskForm):
    password = PasswordField('Password', validators=[DataRequired()])
    password2 = PasswordField(
        'Repeat Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Request Password Reset')    

class MessageForm(FlaskForm):
    message = StringField('', validators=[DataRequired(), Length(min=0, max=140)])
    submit = SubmitField('Submit')

# from app.models import emp_Department
# from app import db
class EditMemberForm(FlaskForm):
    image = FileField('Image for avatar', validators=[
        FileAllowed(['jpg', 'png'], 'The file format should be .jpg or .png.')
    ])
    fullname = StringField('Full name', validators=[Length(min=0, max=140)])
    emp_code = StringField('Emp code', validators=[Length(min=0, max=20)])
    # departments = db.session.query(emp_Department).order_by(emp_Department.id.asc()).all()
    department_id = SelectField('Department', choices=[], coerce=int)
    role_id = SelectField('Role', choices=[], coerce=int)
    about_me = TextAreaField('About me', validators=[Length(min=0, max=140)])
    submit = SubmitField('Submit')
    def __init__(self, departments, *args, **kwargs):
        super(EditMemberForm, self).__init__(*args, **kwargs)
        self.departments = departments

class EditDepartmentForm(FlaskForm):
    name = StringField('Name', validators=[Length(min=0, max=140)])
    telegram_group = StringField('Invited Link', validators=[Length(min=0, max=140)])
    submit = SubmitField('Submit')
    
class FaceIdForm(FlaskForm):
    user_id = SelectField('Select Username', choices=[], coerce=int)
    submit = SubmitField('Submit')


class ChangePasswordForm(FlaskForm):
    current_password = PasswordField('Current Password', validators=[DataRequired()])
    new_password = PasswordField('New Password', validators=[DataRequired()])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired()])
    submit = SubmitField('Change Password')

class UnknownMember(FlaskForm):
    user_id = SelectField('Select Username', choices=[], coerce=int)
    submit = SubmitField('Change')

class UnknownVisitor(FlaskForm):
    visitor_id = SelectField('Select Visitor name', choices=[], coerce=int)
    submit = SubmitField('Update')

class VisitorForm(FlaskForm):
    name = StringField('Name', validators=[Length(min=0, max=140)])
    company = StringField('Company', validators=[Length(min=0, max=140)])
    id_card = StringField('ID Card', validators=[Length(min=0, max=140)])
    phone = StringField('Phone Number', validators=[Length(min=0, max=25)])
    vip = BooleanField('Vip')
    submit = SubmitField('Submit')

class VisitorEventForm(FlaskForm):
    visitor = SelectField('Visitor', choices=[], coerce=int)
    user_id = SelectField('Related person', choices=[], coerce=int)
    content = TextAreaField('Visited for', validators=[Length(min=0, max=140)])
    note = TextAreaField('Note', validators=[Length(min=0, max=140)])
    start_time = StringField('Start time')
    end_time = StringField('End time')
    submit = SubmitField('Submit')

class ReportsForm(FlaskForm):
    Member = SubmitField(label='Member')
    ThisWeek = SubmitField(label='This Week')
    ThisMonth = SubmitField(label='This Month')
    LastWeek = SubmitField(label='Last Week')
    LastMonth = SubmitField(label='Last Month')