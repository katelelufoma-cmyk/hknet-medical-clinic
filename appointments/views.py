from datetime import datetime, time
from django.shortcuts import render
from django.utils import timezone
from .models import Doctor, Appointment

def book_appointment(request):
    doctors = Doctor.objects.all()
    success = False
    error = None

    if request.method == 'POST':
        patient_name = request.POST.get('patient_name')
        patient_phone = request.POST.get('patient_phone')
        patient_email = request.POST.get('patient_email')
        doctor_id = request.POST.get('doctor')
        appointment_date_str = request.POST.get('appointment_date')
        appointment_time_str = request.POST.get('appointment_time')
        reason = request.POST.get('reason')

        try:
            appt_date = datetime.strptime(appointment_date_str, '%Y-%m-%d').date()
            appt_time = datetime.strptime(appointment_time_str, '%H:%M').time()
        except (ValueError, TypeError):
            error = "Please enter a valid date and time."
            return render(request, 'book.html', {'doctors': doctors, 'success': success, 'error': error})

        today = timezone.localdate()
        now_time = timezone.localtime().time()

        # 1. Block past dates
        if appt_date < today:
            error = "You cannot book an appointment in the past. Please choose today or a future date."
        # 2. Block past times if booking for today
        elif appt_date == today and appt_time <= now_time:
            error = "That time has already passed today. Please choose a later time."
        # 3. Block Sundays (Monday=0 ... Sunday=6)
        elif appt_date.weekday() == 6:
            error = "Hknet Medical Clinic is closed on Sundays. Please choose Monday through Saturday."
        # 4. Block after-hours times (Open 08:00 to 17:00)
        elif appt_time < time(8, 0) or appt_time > time(17, 0):
            error = "Our clinic hours are 08:00 to 17:00. Please select a time within working hours."
        else:
            doctor = Doctor.objects.get(id=doctor_id)
            already_booked = Appointment.objects.filter(
                doctor=doctor,
                appointment_date=appt_date,
                appointment_time=appt_time
            ).exclude(status__in=['Cancelled', 'CANCELLED']).exists()

            if already_booked:
                error = f"Dr. {doctor.name} is already booked on {appt_date} at {appt_time.strftime('%H:%M')}. Please choose another time."
            else:
                Appointment.objects.create(
                    patient_name=patient_name,
                    patient_phone=patient_phone,
                    patient_email=patient_email,
                    doctor=doctor,
                    appointment_date=appt_date,
                    appointment_time=appt_time,
                    reason=reason
                )
                success = True

    return render(request, 'book.html', {
        'doctors': doctors,
        'success': success,
        'error': error
    })

def check_status(request):
    appointments = None
    phone = ''
    message = None

    if request.method == 'POST':
        phone = request.POST.get('patient_phone', '').strip()
        cancel_id = request.POST.get('cancel_id')

        if cancel_id and phone:
            appt = Appointment.objects.filter(id=cancel_id, patient_phone=phone).first()
            if appt and appt.status not in ['Cancelled', 'Completed']:
                appt.status = 'Cancelled'
                appt.save()
                message = f"Your appointment on {appt.appointment_date} at {appt.appointment_time} has been cancelled."

        if phone:
            appointments = Appointment.objects.filter(patient_phone=phone).order_by('-appointment_date', '-appointment_time')

    return render(request, 'status.html', {
        'appointments': appointments,
        'phone': phone,
        'message': message
    })