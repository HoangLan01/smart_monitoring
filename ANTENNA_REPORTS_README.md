# ✅ Báo Cáo Tự Động Đã Được Kích Hoạt!

## 🎯 Thay đổi mới nhất

Bây giờ hệ thống **TỰ ĐỘNG chạy trong Flask app** - không cần thiết lập cron hay Task Scheduler nữa!

### ⚡ Cách hoạt động

Khi bạn **khởi động Flask app**, scheduler sẽ tự động:
- ✅ Khởi chạy trong background
- ✅ Chạy báo cáo **mỗi thứ Hai lúc 00:00**
- ✅ Tự động lưu vào folder `reports/antenna_usage/`

### 🚀 Cách sử dụng

#### 1. Khởi động Flask App (như bình thường)

```bash
# Chạy Flask app của bạn
python auth.py
# hoặc
flask run
```

**Khi app khởi động, bạn sẽ thấy log:**
```
✅ Automatic report scheduler initialized successfully
📅 Weekly antenna reports will be generated every Monday at 00:00
```

#### 2. Kiểm tra trạng thái Scheduler

Scheduler sẽ tự động chạy trong background. Bạn không cần làm gì thêm!

Để kiểm tra:
```python
from libs.reports.scheduler import get_scheduler_status

status = get_scheduler_status()
print(status)
# {'running': True, 'jobs': [{'id': 'weekly_antenna_report', 'name': 'Generate Weekly Antenna Usage Report', 'next_run': '2025-12-09 00:00:00'}]}
```

#### 3. Trigger thủ công (nếu cần)

Nếu muốn tạo báo cáo ngay lập tức:

**Qua Web UI:**
- Vào `/sc/antenna_reports`
- Click **Generate Report**

**Qua code:**
```python
from libs.reports.scheduler import trigger_report_now
trigger_report_now()
```

### 📦 Dependencies đã thêm

✅ Đã cài đặt:
- `APScheduler` - Thư viện lập lịch tác vụ
- `openpyxl` - Tạo file Excel

### 📁 Files mới tạo

```
libs/reports/scheduler.py         ⭐ Scheduler module mới
app/__init__.py                    ✏️ Đã thêm init scheduler
requirements.txt                   ✏️ Đã thêm APScheduler, openpyxl
```

### ⚙️ Cấu hình Scheduler

**Mặc định:** Chạy mỗi **thứ Hai lúc 00:00**

Nếu muốn thay đổi, sửa file `libs/reports/scheduler.py`:

```python
# Ví dụ: Chạy mỗi ngày lúc 2 giờ sáng
scheduler.add_job(
    func=generate_weekly_report_job,
    trigger=CronTrigger(hour=2, minute=0),  # Thay đổi ở đây
    ...
)

# Ví dụ: Chạy mỗi thứ Tư lúc 18:00
scheduler.add_job(
    func=generate_weekly_report_job,
    trigger=CronTrigger(day_of_week='wed', hour=18, minute=0),
    ...
)
```

### 🔍 Kiểm tra Logs

Scheduler sẽ ghi log vào console/log file của Flask:

```
INFO - Starting automatic weekly antenna report generation...
INFO - ✅ Automatic report generated successfully: reports/antenna_usage/2025_W49_antenna_usage.xlsx
```

Nếu có lỗi:
```
ERROR - ❌ Failed to generate automatic report: [error message]
```

### ✨ Ưu điểm so với Cron/Task Scheduler

| Tính năng | APScheduler (Mới) | Cron/Task Scheduler (Cũ) |
|-----------|-------------------|---------------------------|
| **Thiết lập** | ✅ Tự động khi start app | ❌ Phải config thủ công |
| **Chạy khi app tắt** | ❌ Không | ✅ Có (nếu dùng service) |
| **Log tập trung** | ✅ Cùng Flask log | ❌ Log riêng |
| **Dễ debug** | ✅ Dễ | ❌ Khó hơn |
| **Cross-platform** | ✅ Windows/Linux/Mac | ❌ Phải config khác nhau |

### 🎯 Lời khuyên

**Nên dùng APScheduler khi:**
- ✅ Flask app chạy 24/7
- ✅ Muốn setup đơn giản
- ✅ Cần debug và monitor dễ

**Nên dùng Cron/Task Scheduler khi:**
- ✅ Muốn chạy độc lập với Flask app
- ✅ Flask app không chạy liên tục
- ✅ Cần chạy ngay cả khi app tắt

### 📝 Lưu ý quan trọng

1. **Scheduler chỉ hoạt động khi Flask app đang chạy**
   - Nếu app tắt, scheduler cũng tắt
   - Khởi động lại app → scheduler tự động khởi động lại

2. **Multiple instances**
   - Nếu chạy nhiều instance Flask (load balancing), mỗi instance sẽ có scheduler riêng
   - Có thể gây duplicate reports
   - **Giải pháp:** Chỉ enable scheduler trên 1 instance hoặc dùng distributed lock

3. **Timezone**
   - Mặc định dùng timezone của server
   - Báo cáo chạy lúc 00:00 theo giờ server

### 🔧 Tắt Scheduler (nếu cần)

Nếu không muốn dùng auto scheduler, comment out đoạn này trong `app/__init__.py`:

```python
# Initialize automatic report scheduler
# try:
#     from libs.reports.scheduler import init_scheduler
#     init_scheduler(app)
#     ...
# except Exception as e:
#     ...
```

---

## 🎉 Hoàn thành!

Bây giờ hệ thống sẽ **TỰ ĐỘNG tạo báo cáo** mỗi thứ Hai lúc 00:00, không cần bạn làm gì cả!

**Bước tiếp theo:**
1. ✅ Khởi động Flask app
2. ✅ Kiểm tra log xem scheduler đã start chưa
3. ✅ Đợi đến thứ Hai hoặc trigger thủ công để test
4. ✅ Xem báo cáo trong `reports/antenna_usage/`

---

**❓ Câu hỏi thường gặp:**

**Q: Làm sao biết scheduler đang chạy?**
A: Check log khi start app, sẽ thấy message "✅ Automatic report scheduler initialized successfully"

**Q: Báo cáo sẽ chạy lúc nào lần đầu?**
A: Vào thứ Hai tuần sau lúc 00:00 (nếu bây giờ là thứ 3, sẽ phải đợi đến thứ Hai tuần sau)

**Q: Có thể test ngay không?**
A: Có! Vào `/sc/antenna_reports` và click "Generate Report" để test thủ công

**Q: App restart có mất báo cáo đã tạo không?**
A: Không, báo cáo đã lưu trong `reports/antenna_usage/` sẽ không bị mất
