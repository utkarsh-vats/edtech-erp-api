import uuid
from django.db import models

# Base Model
class BaseModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


# School (Tenant)
class School(BaseModel):
    class Medium_Choices(models.TextChoices):
        ENGLISH = 'en', 'English'
        HINDI = 'hi', 'Hindi'
        OTHER = 'other', 'Other'

    name = models.CharField(max_length=255)
    address = models.TextField(null=True, blank=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    code = models.CharField(max_length=20, null=True, blank=True)
    board = models.CharField(max_length=20, null=True, blank=True)
    logo = models.ImageField(upload_to='logos/', null=True, blank=True)
    medium = models.CharField(max_length=20, choices=Medium_Choices.choices, default=Medium_Choices.ENGLISH)

    is_active = models.BooleanField(default=True)


    def __str__(self):
        return f"{self.name} - {self.code}"
    

# Tenant User
class TenantUser(BaseModel):
    class Role_Choices(models.TextChoices):
        ADMIN = 'admin', 'Admin'
        TEACHER = 'teacher', 'Teacher'
        STUDENT = 'student', 'Student'
        PARENT = 'parent', 'Parent'
        STAFF = 'staff', 'Staff'

    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, related_name='tenant_profiles')
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='users')
    role = models.CharField(max_length=20, choices=Role_Choices.choices, default=Role_Choices.STAFF)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'school'], name='unique_user_school')
        ]

    def __str__(self):
        return f"{self.user.username} ({self.role}) - {self.school.name}"
    

# Student
class Student(BaseModel):
    class Gender_Choices(models.TextChoices):
        MALE = 'male', 'Male'
        FEMALE = 'female', 'Female'
        OTHER = 'other', 'Other'

    class Class_Choices(models.TextChoices):
        NUR = 'nur', 'Nursery'
        LKG = 'lkg', 'LKG'
        UKG = 'ukg', 'UKG'
        ONE = '1', '1'
        TWO = '2', '2'
        THREE = '3', '3'
        FOUR = '4', '4'
        FIVE = '5', '5'
        SIX = '6', '6'
        SEVEN = '7', '7'
        EIGHT = '8', '8'
        NINE = '9', '9'
        TEN = '10', '10'
        ELEVEN = '11', '11'
        TWELVE = '12', '12'

    class Category_Choices(models.TextChoices):
        GENERAL = 'general', 'General'
        OBC = 'obc', 'OBC'
        SC = 'sc', 'SC'
        ST = 'st', 'ST'
        OTHER = 'other', 'Other'

    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='students')
    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=20, choices=Gender_Choices.choices, default=Gender_Choices.MALE)
    phone_number = models.CharField(max_length=20, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    class_name = models.CharField(max_length=20, choices=Class_Choices.choices, default=Class_Choices.ONE)
    section = models.CharField(max_length=10, null=True, blank=True)  # A, B, C, etc.
    roll_number = models.CharField(max_length=20, null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    enrollment_number = models.CharField(max_length=20, null=True, blank=True)
    pen = models.CharField(max_length=20, null=True, blank=True)
    enrollment_date = models.DateField(null=True, blank=True)
    guardian_name = models.CharField(max_length=255, null=True, blank=True)
    father_name = models.CharField(max_length=255, null=True, blank=True)
    mother_name = models.CharField(max_length=255, null=True, blank=True)
    nationality = models.CharField(max_length=255, null=True, blank=True)
    religion = models.CharField(max_length=255, null=True, blank=True)
    blood_group = models.CharField(max_length=20, null=True, blank=True)
    caste = models.CharField(max_length=255, null=True, blank=True)
    category = models.CharField(max_length=20, choices=Category_Choices.choices, default=Category_Choices.GENERAL)
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['school', 'enrollment_number'],
                name='unique_enrollment_number',
                condition=models.Q(enrollment_number__isnull=False)
            )
        ]
        ordering = ['class_name', 'section', 'roll_number']

    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.school.name}"
    
# Subjects
class Subject(BaseModel):
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='subjects')
    name = models.CharField(max_length=100)  # Mathematics, Science, Hindi
    code = models.CharField(max_length=20, null=True, blank=True)  # MATH, SCI

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['school', 'name'], name='unique_subject_per_school')
        ]

    def __str__(self):
        return f"{self.name} - {self.code} ({self.school.name})"
    
# Teachers
class Teacher(BaseModel):
    tenant_user = models.OneToOneField(TenantUser, on_delete=models.CASCADE, related_name='teacher', limit_choices_to={'role': 'teacher'})
    subjects = models.ManyToManyField(Subject,blank=True, related_name='teachers')
    employee_id = models.CharField(max_length=20, null=True, blank=True)
    hire_date = models.DateField(null=True, blank=True)
    assigned_classes = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.tenant_user.user.username} - {self.tenant_user.school.name}"


# Exam — school-level exam definition
class Exam(BaseModel):
    class ExamType_Choices(models.TextChoices):
        UNIT_TEST = 'unit_test', 'Unit Test'
        HALF_YEARLY = 'half_yearly', 'Half Yearly'
        ANNUAL = 'annual', 'Annual'
        CLASS_TEST = 'class_test', 'Class Test'

    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='exams')
    name = models.CharField(max_length=255)  # "First Unit Test 2026-2027"
    exam_type = models.CharField(max_length=20, choices=ExamType_Choices.choices)
    academic_year = models.CharField(max_length=20)  # "2026-2027"
    class_name = models.CharField(max_length=20, choices=Student.Class_Choices.choices)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    max_marks = models.DecimalField(max_digits=5, decimal_places=2, default=100)
    passing_marks = models.DecimalField(max_digits=5, decimal_places=2, default=33)
    is_published = models.BooleanField(default=False)
    # results visible to students/parents only when published

    class Meta:
        ordering = ['-start_date']

    def __str__(self):
        return f"{self.name} - {self.class_name} ({self.school.name})"


# ExamResult — per student, per subject, per exam
class ExamResult(BaseModel):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='results')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='exam_results')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='results')
    marks_obtained = models.DecimalField(max_digits=5, decimal_places=2)
    remarks = models.CharField(max_length=255, null=True, blank=True)
    # teacher who marked it
    marked_by = models.ForeignKey(
        TenantUser, on_delete=models.SET_NULL,
        null=True, related_name='marked_results'
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['exam', 'student', 'subject'],
                name='unique_result_per_student_subject_exam'
            )
        ]
        ordering = ['student', 'subject']

    def __str__(self):
        return f"{self.student.first_name} - {self.subject.name} - {self.marks_obtained}/{self.exam.max_marks}"


# Homework
class Homework(BaseModel):
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='homework')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='homework')
    class_name = models.CharField(max_length=20, choices=Student.Class_Choices.choices)
    title = models.CharField(max_length=255)
    description = models.TextField()
    due_date = models.DateField()
    assigned_by = models.ForeignKey(
        TenantUser, on_delete=models.SET_NULL,
        null=True, related_name='assigned_homework'
    )

    class Meta:
        ordering = ['-due_date']

    def __str__(self):
        return f"{self.title} - {self.class_name} ({self.due_date})"


# Notice — school-wide or class-specific announcements
class Notice(BaseModel):
    class Audience_Choices(models.TextChoices):
        ALL = 'all', 'All'
        TEACHERS = 'teachers', 'Teachers Only'
        STUDENTS = 'students', 'Students Only'
        SPECIFIC_CLASS = 'specific_class', 'Specific Class'

    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='notices')
    title = models.CharField(max_length=255)
    content = models.TextField()
    audience = models.CharField(max_length=20, choices=Audience_Choices.choices, default=Audience_Choices.ALL)
    target_class = models.CharField(
        max_length=20, choices=Student.Class_Choices.choices,
        null=True, blank=True
    )
    # only used when audience = 'specific_class'
    posted_by = models.ForeignKey(
        TenantUser, on_delete=models.SET_NULL,
        null=True, related_name='posted_notices'
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.audience})"


# Attendance Record
class AttendanceRecord(BaseModel):
    class Status_Choices(models.TextChoices):
        PRESENT = 'present', 'Present'
        ABSENT = 'absent', 'Absent'
        LEAVE = 'leave', 'Leave'
        HALF_DAY = 'half_day', 'Half Day'

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendance')
    date = models.DateField()
    status = models.CharField(max_length=20, choices=Status_Choices.choices, default=Status_Choices.PRESENT)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['student', 'date'], name='unique_student_date')
        ]
        ordering = ['-date']

    def __str__(self):
        return f"{self.student.first_name} - {self.date} ({self.status})"

# Fee Invoice
class FeeInvoice(BaseModel):
    class Status_Choices(models.TextChoices):
        PENDING = 'pending', 'Pending'
        PAID = 'paid', 'Paid'
        OVERDUE = 'overdue', 'Overdue'
        PARTIAL = 'partial', 'Partial'

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='invoices')
    amount_due = models.DecimalField(max_digits=10, decimal_places=2)
    due_date = models.DateField()
    status = models.CharField(max_length=20, choices=Status_Choices.choices, default=Status_Choices.PENDING)
    description = models.CharField(max_length=255, default='Monthly Fee')

    class Meta:
        ordering = ['-due_date']

    def __str__(self) -> str:
        return f"Invoices #{str(self.id)[:8]} - {self.student.first_name} {self.student.last_name}"

# Payment
class Payment(BaseModel):
    class PaymentMethod_Choices(models.TextChoices):
        CASH = 'cash', 'Cash'
        UPI = 'upi', 'UPI'
        BANK_TRANSFER = 'bank_transfer', 'Bank Transfer'
        CHEQUE = 'cheque', 'Cheque'
        CARD = 'card', 'Card'
        OTHER = 'other', 'Other'

    invoice = models.ForeignKey(FeeInvoice, on_delete=models.CASCADE, related_name='payments')
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateField(auto_now_add=True)
    payment_method = models.CharField(max_length=20, choices=PaymentMethod_Choices.choices, default=PaymentMethod_Choices.CASH)
    remarks = models.TextField(null=True, blank=True)

    class Meta:
        ordering = ['-payment_date']

    def __str__(self):
        return f"Payment ₹{self.amount_paid} → Invoice #{str(self.invoice.id)[:8]}"





