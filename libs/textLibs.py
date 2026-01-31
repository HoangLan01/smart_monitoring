import imaplib
import email
from email.header import decode_header
import json
import os, re
import uuid
import logging

from pathlib import Path
import csv
import xlrd
import xlwt
from bs4 import BeautifulSoup
import xlwt
from datetime import datetime

from libs.models import DefaultObject, serializable, ListObject
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename
from io import BytesIO, StringIO
import requests
from pathlib import Path
from enum import Enum
import openpyxl as xl

from lxml import etree

# for extract Text
import platform, sys
from pathlib import Path

import docx
import zipfile
import os
import shutil
from pptx import Presentation
import subprocess
import PyPDF2 
import tempfile

ostype = platform.system()


class MIME_types(Enum):
    epub="application/epub+zip"
    gz="application/gzip"
    jar="application/java-archive"
    json="application/json"
    jsonld="application/ld+json"
    doc="application/msword"
    bin="application/octet-stream"
    ogx="application/ogg"
    pdf="application/pdf"
    rtf="application/rtf"
    azw="application/vnd.amazon.ebook"
    mpkg="application/vnd.apple.installer+xml"
    xul="application/vnd.mozilla.xul+xml"
    xls="application/msexcel"
    eot="application/vnd.ms-fontobject"
    ppt="application/mspowerpoint"
    odp="application/vnd.oasis.opendocument.presentation"
    ods="application/vnd.oasis.opendocument.spreadsheet"
    odt="application/vnd.oasis.opendocument.text"
    pptx="application/vnd.openxmlformats-officedocument.presentationml.presentation"
    xlsx="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    docx="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    rar="application/vnd.rar"
    vsd="application/vnd.visio"
    _7z="application/x-7z-compressed"
    abw="application/x-abiword"
    bz="application/x-bzip"
    bz2="application/x-bzip2"
    cda="application/x-cdf"
    csh="application/x-csh"
    arc="application/x-freearc"
    xhtml="application/xhtml+xml"
    php="application/x-httpd-php"
    xml="application/xml"
    sh="application/x-sh"
    swf="application/x-shockwave-flash"
    tar="application/x-tar"
    zip="application/zip"
    aac="audio/aac"
    mid="audio/midi audio/x-midi"
    midi="audio/midi audio/x-midi"
    mp3="audio/mpeg"
    oga="audio/ogg"
    opus="audio/opus"
    wav="audio/wav"
    weba="audio/webm"
    otf="font/otf"
    ttf="font/ttf"
    woff="font/woff"
    woff2="font/woff2"
    bmp="image/bmp"
    gif="image/gif"
    jpeg="image/jpeg"
    jpg="image/jpeg"
    png="image/png"
    svg="image/svg+xml"
    tif ="image/tiff"
    tiff="image/tiff"
    ico="image/vnd.microsoft.icon"
    webp="image/webp"
    ics="text/calendar"
    css="text/css"
    csv="text/csv"
    htm ="text/html"
    html="text/html"
    mjs="text/javascript"
    js="text/javascript"
    txt="text/plain"
    _3gp="video/3gpp"
    _3g2="video/3gpp2"
    ts="video/mp2t"
    mp4="video/mp4"
    mpeg="video/mpeg"
    ogv="video/ogg"
    webm="video/webm"
    avi="video/x-msvideo"
    eml = "message/rfc822"
    kml = 'application/vnd.google-earth.kml+xml'

    flv='video/flv'
    dv='video/dv'
    mov='video/mov'
    pop3='message/rfc822'
    smtp='message/rfc822'
    imap4='message/rfc822'
    coreemail='message/rfc822'
    udp='application/udp'
    tcp='application/tcp'
    ah='application/ah'
    git='application/git'
    esp='application/esp'

    @classmethod
    def from_name(cls, name):
        try:
            resp = MIME_types[name].value
            return resp
        except:
            pass
        try:
            resp = MIME_types['_'+name].value
            return resp
        except:
            pass
        return None
    @classmethod
    def get_list(cls):
        resp = []
        for p in dir(MIME_types):
            attr = getattr(MIME_types, p)
            if not isinstance(attr, Enum):
                continue
            print(attr.name)
            key = attr.name
            if key[0]=='_':
                key = key[1:]
            resp.append(key)
        pass
        return resp

def get_dirs(directory, file_allows = ['xml']):
    file_allows = file_allows
    dirpath = Path(directory)
    assert dirpath.is_dir()
    file_list = []
    for x in dirpath.iterdir():
        if x.is_file():
            temp_filename, temp_file_extension = os.path.splitext(x)
            temp_file_extension = temp_file_extension.lower()[1:]
            if temp_file_extension in file_allows: 
                file_list.append(str(x))
        elif x.is_dir():
            file_list.extend(get_dirs(x,file_allows = file_allows))
    return file_list

def oFileIO(file = None):
    from urllib.parse import urlparse
    resp = None
    if not isinstance(file, str):
        try:
            if file.filename:
                content = file.stream.read()
                filename = file.filename
                temp_filename, temp_file_extension = os.path.splitext(filename)
                temp_file_extension = temp_file_extension.lower()[1:]
                content_type  = MIME_types.from_name(temp_file_extension)
                image = BytesIO(content)
                file = FileStorage(stream = image, content_type = content_type)
                file.filename = filename
                resp = file
                return resp
        except ValueError as err:
            return resp
        return resp
    isPass = False
    s = str(file)
    temp_filename, temp_file_extension = os.path.splitext(s)
    temp_file_extension = temp_file_extension.lower()[1:]
    content_type  = MIME_types.from_name(temp_file_extension)
    

    filename = ''
    if s.startswith('http'):
        try:
            a = urlparse(s)
            filename = secure_filename(os.path.basename(a.path))
            _resp = requests.get(s)
            if _resp.ok:
                content = _resp.content
                isPass = True
        except ValueError as err:
            isPass = False
            print(err.args)
    elif os.path.isfile(s):
        try:
            f = open(s, 'rb')
            content = f.read()
            f.close()
            p = Path(s)
            filename = secure_filename(p.name)
            isPass = True
        except ValueError as err:
            isPass = False
            print(err.args)
    if isPass:
        image = BytesIO(content)
        file = FileStorage(stream = image, content_type = content_type)
        file.filename = filename
        # print(file.content_type, file.headers )
        resp = file
        return resp
    return resp

class oTextExtractFile(DefaultObject):
    # img_extentions = ['jpg','jpeg','png','gif','tiff']
    img_extentions = []
    # exts_allows = img_extentions + ['doc', 'docx', 'ppt', 'pptx', 'pdf']
    exts_allows = img_extentions + ['docx', 'pptx', 'pdf']
    languages = ['Vietnamese', 'chi_sim', 'jpn', 'kor', 'rus', 'eng', 'chi_tra']
    def __init__(self, file):
        self.file_io = None
        self._root = None
        self._tree = None
        self.items = []
        self.headers = []
        self.text = ''
        self.images = []
        self.tmp_files = []
        self.tmp_fiename = None
        self.img_content_type = [MIME_types.from_name(ext) for ext in self.img_extentions]
        self.soffice = 'C:/Program Files/LibreOffice/program/soffice.exe'
        self.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        filename = 'test.test'
        self.file_io = None
        if isinstance (file, str):
            filename = str(file)
        elif hasattr(file, 'filename'):
            try:
                filename = file.filename
            except:
                pass
        temp_filename, temp_file_extension = os.path.splitext(filename)
        temp_file_extension = str(temp_file_extension[1:]).lower()
        if temp_file_extension in self.exts_allows:
            self.file_io = oFileIO(file)
    
    def RefineText(self):
        if self.text!='':
            import re
            _text = self.text
            # _text = _text.replace('\r', ' ').replace('\n', ' ')
            _text = re.sub('[^a-zA-Z0-9 \n\.]', '', _text)
            _text = re.sub("\s\s+" , " ", _text)
            # _text = _text[0:8000]
            return _text
        else:
            return ''

    def submit(self):
        file_io = self.file_io
        # doc
        if file_io and file_io.content_type=="application/msword":
            fd, filename = tempfile.mkstemp()
            os.close(fd)
            self.tmp_fiename = filename
            self.tmp_files.append(filename)
            self.tmp_files.append(filename+'.doc')
            self.tmp_files.append(filename+'.docx')
            file_io.save(filename+'.doc')
            if self.doc2docx(filename+'.doc'):
                self.docx_extracttext(filename+'.docx')
                self.docx_extractimgs(filename+'.docx')
            self.close()
        # docx
        if file_io and file_io.content_type=="application/vnd.openxmlformats-officedocument.wordprocessingml.document":
            fd, filename = tempfile.mkstemp()
            os.close(fd)
            self.tmp_fiename = filename
            self.tmp_files.append(filename)
            self.tmp_files.append(filename+'.docx')
            file_io.save(filename+'.docx')
            self.docx_extracttext(filename+'.docx')
        
        # ppt
        if file_io and file_io.content_type=="application/mspowerpoint":
            fd, filename = tempfile.mkstemp()
            os.close(fd)
            self.tmp_fiename = filename
            self.tmp_files.append(filename)
            self.tmp_files.append(filename+'.ppt')
            self.tmp_files.append(filename+'.pptx')
            file_io.save(filename+'.ppt')
            if self.ppt2pptx(filename+'.ppt'):
                self.pptx_extracttext(filename+'.pptx')
            self.close()
        # pptx
        if file_io and file_io.content_type=="application/vnd.openxmlformats-officedocument.presentationml.presentation":
            fd, filename = tempfile.mkstemp()
            os.close(fd)
            self.tmp_fiename = filename
            self.tmp_files.append(filename)
            self.tmp_files.append(filename+'.pptx')
            file_io.save(filename+'.pptx')
            self.pptx_extracttext(filename+'.pptx')
            self.close()
        
        # img
        if file_io and file_io.content_type in self.img_content_type:
            temp_filename, temp_file_extension = os.path.splitext(file_io.filename)
            fd, filename = tempfile.mkstemp()
            os.close(fd)
            self.tmp_fiename = filename
            self.tmp_files.append(filename)
            self.tmp_files.append(filename+temp_file_extension)
            file_io.save(filename+temp_file_extension)
            self.ocr(filename+temp_file_extension)
            self.close()
        # pdf
        if file_io and file_io.content_type=="application/pdf":
            fd, filename = tempfile.mkstemp()
            os.close(fd)
            self.tmp_fiename = filename
            self.tmp_files.append(filename)
            self.tmp_files.append(filename+'.pdf')
            file_io.save(filename+'.pdf')
            self.pdf_extracttext(filename+'.pdf')
            self.close()

    def pdf_extracttext(self, docxpath):
        try:
            text = ''
            print(docxpath)
            pdf_file = open(docxpath, 'rb')
            pdfReader = PyPDF2.PdfFileReader(pdf_file)
            number_of_pages = pdfReader.getNumPages()
            text += '\n File Title: '+ pdfReader.getDocumentInfo().title if pdfReader.getDocumentInfo().title is not None else ''
            text += '\n File creator: '+ pdfReader.getDocumentInfo().creator if pdfReader.getDocumentInfo().creator is not None else ''
            for i in range(0, number_of_pages):
                text += '\n --- page: {} --- \n'.format(i)+ str(pdfReader.getPage(i).extractText())
            if len(text)>0:
                self.text = text
            pdf_file.close()
            return True
        except Exception as e:
            if hasattr(e, 'message'):
                print('Error in pdf_extracttext file: '+e.message)
            else:
                print('Error in pdf_extracttext file: '+str(e))
            pass
            return False

    def docx_extracttext(self, docxpath):
        try:
            docText = ''
            document = docx.Document(docxpath)
            docText = '\n\n'.join(
                paragraph.text for paragraph in document.paragraphs
            )
            for table in document.tables:
                data = []
                keys = None
                for i, row in enumerate(table.rows):
                    docText += '\n\n'.join(cell.text for cell in row.cells)
            if len(docText)>0:
                self.text = docText
            return True
        except Exception as e:
            if hasattr(e, 'message'):
                print('Error in remove temperary file: '+e.message)
            else:
                print('Error in remove temperary file: '+str(e))
            pass
            return False

    def pptx_extracttext(self, docxpath):
        try:
            docText = ''
            prs = Presentation(docxpath)
            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        docText += '\n\n'+shape.text
            if len(docText)>0:
                self.text = docText
            return True
        except Exception as e:
            if hasattr(e, 'message'):
                print('Error in remove temperary file: '+e.message)
            else:
                print('Error in remove temperary file: '+str(e))
            pass
            return False

    def docx_extractimgs(self, docxpath):
        try:
            images = []
            doc = zipfile.ZipFile(docxpath)
            for info in doc.infolist():
                if info.filename.endswith((".png", ".jpeg", ".gif")):
                    images.append(info.filename)
                doc.close()
            if len(images)>0:
                self.images = images
            return images
        except Exception as e:
            if hasattr(e, 'message'):
                print('Error in remove temperary file: '+e.message)
            else:
                print('Error in remove temperary file: '+str(e))
            pass
            return False
    
    def doc2docx(self, path):
        print(path)
        s = str(path)
        temp_filename, temp_file_extension = os.path.splitext(s)
        temp_file_extension = temp_file_extension.lower()[1:]
        temp_dirname = os.path.dirname(s)
        if ostype in ['Linux','Windows']:
            try:
                subprocess.call([self.soffice, '--headless', '--convert-to', 'docx', '--outdir', temp_dirname, path])
                return True
            except:
                return False
        else:
            return False

    def ppt2pptx(self, path):
        print(self, path)
        s = str(path)
        temp_filename, temp_file_extension = os.path.splitext(s)
        temp_file_extension = temp_file_extension.lower()[1:]
        temp_dirname = os.path.dirname(s)
        if ostype in ['Linux','Windows']:
            try:
                subprocess.call([self.soffice, '--headless', '--convert-to', 'pptx', '--outdir', temp_dirname, path])
                return True
            except:
                return False
        else:
            return False
    
    def ocr(self, path):
        languages = self.languages
        text_lang = {}
        from cv2 import imread
        import pytesseract
        pytesseract.pytesseract.tesseract_cmd = self.tesseract_cmd
        custom_config = r'--oem 3 --psm 6'
        bgr_img = imread(path)
        text = None
        try:
            for lang in languages:
                _text = pytesseract.image_to_string(bgr_img, config=custom_config, lang='script/'+lang)
                if len(_text)>0:
                    text_lang[lang] = _text
        except:
            try:
                text = pytesseract.image_to_string(bgr_img, config=custom_config, lang="eng")
            except:
                pass
        if text is not None:
            self.text = 'ocr: '+text
        if len(text_lang)>0:
            self.text = 'ocr: '
            for key, value in text_lang.items():
                self.text += '\n ---------- '+key+" ---------- \n "+value
    def close(self):
        for file in self.tmp_files:
            try:
                os.remove(file)
            except Exception as e:
                if hasattr(e, 'message'):
                    print('Error in remove temperary file: '+e.message)
                else:
                    print('Error in remove temperary file: '+str(e))
                pass
