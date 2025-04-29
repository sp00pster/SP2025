import openpyxl, json
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font
from openpyxl.chart import LineChart, BarChart, PieChart, Reference
from openpyxl.chart.label import DataLabelList
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.urls import reverse
from doctor.models import Doctor, Notification
from runtest.models import Test, Result, Response, Stimulus
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.core.mail import send_mail
from django.shortcuts import redirect
from django.db import models
import json

def index(request):
    return HttpResponse("Hello, world. You're at the doctor index.")

def doctor(request):
    return render(request, "doctor/doctor.html")

def test(request):
    return render(request, "doctor/test.html")

@csrf_exempt
def login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            try:
                doctor = Doctor.objects.get(username=username)
                auth_login(request, user)
                return redirect('doctor:homepage')
            except Doctor.DoesNotExist:
                messages.error(request, 'Username and password do not match')
                return render(request, 'doctor/doctor.html', {
                    'username': username,
                    'password': password
                })
        else:
            messages.error(request, 'Username and password do not match')
            return render(request, 'doctor/doctor.html', {
                'username': username,
                'password': password
            })
    
    return redirect('doctor:doctor')

def logout(request):
    auth_logout(request)
    return redirect('doctor:doctor')

@login_required(login_url='doctor:doctor')
@csrf_exempt
def homepage(request):
    try:
        doctor = Doctor.objects.get(username=request.user.username)
        notifications = Notification.objects.filter(doctor=doctor).order_by('-time_created')
        
        # Get tests and results
        tests = Test.objects.filter(doctor=doctor).order_by('-created_time')
        
        # Calculate completion status for all tests
        total_stimuli = Stimulus.objects.filter(is_practice=False).count()
        for test in tests:
            response_count = Response.objects.filter(test=test).count()
            test.is_complete = response_count >= total_stimuli
            test.response_count = response_count
        
        # Split into completed and pending based on response count
        completed_tests = [test for test in tests if test.is_complete]
        pending_tests = [test for test in tests if not test.is_complete]
        
        # Get test results
        results = Result.objects.filter(test__doctor=doctor).order_by('-test__end_time')
        
    except Doctor.DoesNotExist:
        notifications = []
        completed_tests = []
        pending_tests = []
        results = []
    
    return render(request, "doctor/homepage.html", {
        'username': request.user.username,
        'notifications': notifications,
        'completed_tests': completed_tests,
        'pending_tests': pending_tests,
        'results': results
    })

@login_required(login_url='doctor:doctor')
def test_history(request):
    try:
        doctor = Doctor.objects.get(username=request.user.username)
        tests = Test.objects.filter(doctor=doctor).order_by('-created_time')
        
        # Get response count for each test
        for test in tests:
            test.is_complete = test.end_time is not None
            test.right_percent = 0
            test.wrong_percent = 0
            test.avg_latency = 0
            
            if test.is_complete:
                try:
                    # Get responses for test stimuli only (IDs 2-7 and 10-15)
                    test_responses = Response.objects.filter(
                        test=test,
                        stimulus__id__in=[2,3,4,5,6,7,10,11,12,13,14,15]
                    )
                    # Calculate percentages based on correct_percentage values
                    total = test_responses.count()
                    if total > 0:
                        # Calculate average of correct_percentage values
                        avg_correct = test_responses.aggregate(avg=models.Avg('correct_percentage'))['avg']
                        test.right_percent = int(avg_correct) if avg_correct is not None else 0
                        test.wrong_percent = 100 - test.right_percent
                        
                        # Calculate average latency
                        avg_latency = test_responses.aggregate(avg=models.Avg('avg_latency'))['avg']
                        test.avg_latency = round(avg_latency, 2) if avg_latency is not None else 0
                except Exception as e:
                    pass
            
    except Doctor.DoesNotExist:
        tests = []
    
    return render(request, "doctor/test_history.html", {
        'tests': tests
    })

@login_required(login_url='doctor:doctor')
def create_test(request):
    context = {}
    if request.method == 'POST':
        try:
            # Validate age
            patient_age = request.POST.get('patient_age')
            if not patient_age:
                messages.error(request, 'Patient age is required')
                return render(request, "doctor/create_test.html", context)
            
            try:
                patient_age = int(patient_age)
                if patient_age < 0 or patient_age > 120:
                    messages.error(request, 'Patient age must be between 0 and 120')
                    return render(request, "doctor/create_test.html", context)
            except ValueError:
                messages.error(request, 'Invalid age value')
                return render(request, "doctor/create_test.html", context)
            
            # Validate email
            patient_email = request.POST.get("patient_email")

            doctor = Doctor.objects.get(username=request.user.username)
            
            # Get all configuration settings with defaults
            language = request.POST.get('language', 'English')
            voice = request.POST.get('voice', 'Default Voice')
            font_size = request.POST.get('font_size', 'medium')
            font_type = request.POST.get('font_type', 'arial')
            
            # Create the test with all configuration settings
            test = Test.objects.create(
                doctor=doctor,
                patient_age=patient_age,
                language=language,
                voice=voice,
                font_size=font_size,
                font_type=font_type
            )
            
            # Generate test link
            test_link = request.build_absolute_uri(reverse('runtest:start_test', kwargs={'test_id': test.id}))
            
            # Add test link to context
            context['test'] = test
            context['test_link'] = test_link
            context['show_link'] = True
            context['patient_email'] = patient_email
            
        except Doctor.DoesNotExist:
            messages.error(request, 'Doctor not found')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    # Add choices to context for the form
    context['language_choices'] = [
        ('English', 'English'),
        ('German', 'German')
    ]
    
    return render(request, "doctor/create_test.html", context)

@login_required(login_url='doctor:doctor')
def test_statistics(request, test_id):
    test = get_object_or_404(Test, id=test_id)
    
    # Compute stimulus data as before.
    statistics_data = {
        "stimulus_latency": [response.avg_latency for response in test.response_set.all()],
        "stimulus_accuracy": [response.accuracy for response in test.response_set.all()],
        "avg_accuracy": test.result.accuracy if hasattr(test, 'result') else None,
        "avg_latency": test.result.avg_latency if hasattr(test, 'result') else None,
    }
    
    # Now compute aggregated data by age group for the doctor.
    age_bins = [
        ("18–24", 18, 24),
        ("25–34", 25, 34),
        ("35–49", 35, 49),
        ("50–64", 50, 64),
        ("65–79", 65, 79),
        ("80–120", 80, 120)
    ]
    # Get all completed tests for the current doctor.
    all_tests = Test.objects.filter(doctor=test.doctor, end_time__isnull=False)
    group_latency = { label: [] for label, lo, hi in age_bins }
    group_accuracy = { label: [] for label, lo, hi in age_bins }
    
    for t in all_tests:
        # Only consider tests that have a Result.
        if not hasattr(t, 'result'):
            continue
        for label, lo, hi in age_bins:
            if lo <= t.patient_age <= hi:
                group_latency[label].append(t.result.avg_latency)
                group_accuracy[label].append(t.result.accuracy)
                break
    
    age_group_labels = []
    age_group_latency = []
    age_group_accuracy = []
    for label, lo, hi in age_bins:
        age_group_labels.append(label)
        if group_latency[label]:
            avg_lat = sum(group_latency[label]) / len(group_latency[label])
            avg_acc = sum(group_accuracy[label]) / len(group_accuracy[label])
        else:
            avg_lat = 0
            avg_acc = 0
        age_group_latency.append(round(avg_lat, 2))
        age_group_accuracy.append(round(avg_acc, 2))
        
    statistics_data["age_group_labels"] = age_group_labels
    statistics_data["age_group_latency"] = age_group_latency
    statistics_data["age_group_accuracy"] = age_group_accuracy

    # ----- Compute Overall Score with Accuracy and Latency -----
    # Consider non-practice stimuli only.
    stimuli_all = Stimulus.objects.filter(is_practice=False)
    correct_count = 0
    for stimulus in stimuli_all:
        response_obj = Response.objects.filter(test=test, stimulus=stimulus).first()
        if response_obj:
            try:
                # Convert stored JSON strings to lists.
                user_response = json.loads(response_obj.response.replace("'", '"'))
                correct_response = json.loads(stimulus.ordered_sequence.replace("'", '"'))
                if user_response == correct_response:
                    correct_count += 1
            except Exception as e:
                continue
    total_stimuli = stimuli_all.count()
    overall_accuracy = round((correct_count / total_stimuli) * 100, 2) if total_stimuli > 0 else 0

    # Compute a latency score.
    # Lower avg_latency is better; we compare to a target latency.
    if hasattr(test, 'result') and test.result.avg_latency and test.result.avg_latency > 0:
        target_latency = 0.5  # For example, target average latency in seconds.
        # The latency score is a percentage where achieving the target latency gives 100%.
        latency_score = min(100, round((target_latency / test.result.avg_latency) * 100, 2))
    else:
        latency_score = 0

    # Combine the two metrics. For example, 70% weight to accuracy and 30% weight to latency.
    weight_accuracy = 0.7
    weight_latency = 0.3
    combined_score = round((overall_accuracy * weight_accuracy + latency_score * weight_latency), 2)

    statistics_data["overall_score"] = combined_score
    # ------------------------------------

    context = {
         'test': test,
         'statistics_data': json.dumps(statistics_data)
    }
    return render(request, 'doctor/test_statistics.html', context)

def send_email(request):
    if request.method == 'POST':
        recipient_email = request.POST.get('email')
        test_link = request.POST.get('test_link')

        try:
            send_mail(
                # Subject
                'Your PPST Test Link',
                # Message body
                f'Here is your test link:\n {test_link}\n' + 
                'Please do not reply to this email.\n\nThank you,\nPPST Team:\n' +
                'Tyler Walker\nNeiloy Hossain\nJulie Gerber\nLisa Dane\nTony Chen\nMaddy Kunkle\nTrevor Wolffe',
                
                # From email
                'ppstseniorproj@gmail.com',
                [recipient_email],
                fail_silently=False,
            )
            messages.success(request, f'Email sent!')
        except Exception as e:
            messages.error(request, f'Failed to send email: {e}')

    return redirect('doctor:create_test')

def export_test(request, test_id):
    test = get_object_or_404(Test, id=test_id)
    stimuli = Stimulus.objects.filter(is_practice=False).order_by('id')
    
    workbook = openpyxl.Workbook()
    charts = workbook.active
    charts.title = "Charts Dashboard"
    sheet = workbook.create_sheet(title="Raw Data")

    headers = ['ID', 'Span', 'Type', 'Sequence', 'Correct Answer', 'User Answer', 'Correct?', 
               'Avg Latency (ms)', 'Latency 1', 'Latency 2', 'Latency 3', 'Latency 4', 'Latency 5']
    for col_num, header in enumerate(headers, 1):
        sheet.cell(row=1, column=col_num).value = header

    for row_num, stimulus in enumerate(stimuli, start=2):
        response = Response.objects.filter(test=test, stimulus=stimulus).first()
        type = 'Digit' if stimulus.numbers_only else 'Mixed'
        sequence = ''.join(json.loads(stimulus.sequence.replace("'", '"')))
        correct_answer = ''.join(json.loads(stimulus.ordered_sequence.replace("'", '"')))
        if response:
            user_response = ''.join(json.loads(response.response.replace("'", '"')))
            is_correct = user_response == correct_answer
            avg_latency = response.avg_latency
        
            # Load latencies from the JSON field
            latencies_list = response.latencies if response.latencies else []
        else:
            user_response = None
            is_correct = None
            avg_latency = None
            latencies_list = []

        sheet.cell(row=row_num, column=1).value = stimulus.id
        sheet.cell(row=row_num, column=2).value = stimulus.span
        sheet.cell(row=row_num, column=3).value = type
        sheet.cell(row=row_num, column=4).value = sequence
        sheet.cell(row=row_num, column=5).value = correct_answer
        sheet.cell(row=row_num, column=6).value = user_response
        sheet.cell(row=row_num, column=7).value = '✅' if is_correct else '❌'
        sheet.cell(row=row_num, column=8).value = round(avg_latency, 2) if avg_latency else None
        
        # Write individual latencies into columns 9, 10, 11, 12, 13 (I, J, K, L, M)
        for i, latency in enumerate(latencies_list):
            sheet.cell(row=row_num, column=9 + i).value = round(latency, 2)
        
        sheet["G14"] = '=(COUNTIF(G2:G13,"✅"))/COUNTA(G2:G13)'
        sheet["G14"].font = Font(bold=True)
        sheet["G14"].number_format = '0.00%'
        
        # Total Average Latency Calculation
        sheet["H14"] = '=AVERAGE(H2:H13)'
        sheet["H14"].font = Font(bold=True)
        sheet["H14"].number_format = '0.00'
        
        # ------------------------------------
        # PIE CHART ACCURACY PERCENTAGE
        # ------------------------------------
        
        # Accuracy Percentage Calculation
        sheet["A20"] = '% Yes'
        sheet["B20"] = '=COUNTIF(G2:G13, "✅")'
        sheet["A21"] = '% No'
        sheet["B21"] = '=COUNTIF(G2:G13, "❌")'
        
        # Pie Chart for Accuracy
        pie = PieChart()
        pie.title = "Accuracy Percentage"  # Add a newline for spacing
        labels = Reference(sheet, min_col=1, min_row=20, max_row=21)
        data = Reference(sheet, min_col=2, min_row=20, max_row=21)
        pie.add_data(data, titles_from_data=False)
        pie.set_categories(labels)
        
        # Add percentage labels
        pie.dataLabels = DataLabelList()
        pie.dataLabels.showVal = False
        pie.dataLabels.showPercent = True
        
        # Insert into charts sheet
        charts.add_chart(pie, "A1")
        
        
        # ------------------------------------
        # COLUMN CHART LATENCY BY SPAN LENGTH
        # ------------------------------------
        
        # Average Latency by Span Calculation
        sheet["A24"] = 'Span'
        sheet["A25"] = 'Span Length 4'
        sheet["A26"] = 'Span Length 5'
        sheet["B24"] = 'Avg Latency (ms)'
        sheet["B25"] = '=AVERAGEIFS(H2:H13, B2:B13, 4)'
        sheet["B26"] = '=AVERAGEIFS(H2:H13, B2:B13, 5)'
        
        bar = BarChart()
        bar.title = "Average Latency by Span"
        bar.y_axis.title = 'Average Latency (ms)'
        bar.x_axis.title = 'Span'

        data = Reference(sheet, min_col=2, min_row=24, max_row=26)
        cats = Reference(sheet, min_col=1, min_row=25, max_row=26)
        bar.add_data(data, titles_from_data=True)
        bar.set_categories(cats)
        bar.dataLabels = DataLabelList()
        bar.dataLabels.showVal = True
        charts.add_chart(bar, "I1")
        
        # -------------------------------------------
        # BAR CHART ACCURACY BY STIMULUS TYPE
        # -------------------------------------------
        
        sheet["A30"] = 'Type'
        sheet["B30"] = 'Accuracy (%)'
        sheet["A31"] = 'Digit'
        sheet["A32"] = 'Mixed'
        sheet["B31"]= '=COUNTIF(G2:G7,"✅")/6'
        sheet["B31"].number_format = '0.00%'
        sheet["B32"]= '=COUNTIF(G8:G13,"✅")/6'
        sheet["B32"].number_format = '0.00%'
        
        bar2 = BarChart()
        bar2.type = "bar"
        bar2.title = "Accuracy by Stimulus Type"
        bar2.y_axis.title = 'Type'
        bar2.x_axis.title = 'Accuracy (%)'
        data = Reference(sheet, min_col=2, min_row=30, max_row=32)
        cats = Reference(sheet, min_col=1, min_row=31, max_row=32)
        bar2.add_data(data, titles_from_data=True)
        bar2.set_categories(cats)
        bar2.dataLabels = DataLabelList()
        bar2.dataLabels.showVal = True
        charts.add_chart(bar2, "A15")
        
        # -------------------------------------------
        # LINE CHART LATENCY OVER TIME
        # -------------------------------------------
        
        line = LineChart()
        line.title = "Latency Over Time"
        line.y_axis.title = 'Latency (ms)'
        line.x_axis.title = 'Stimulus ID'
        data = Reference(sheet, min_col=8, min_row=1, max_row=13)
        cats = Reference(sheet, min_col=1, min_row=2, max_row=13)
        line.add_data(data, titles_from_data=True)
        line.set_categories(cats)
        charts.add_chart(line, "I15")
        
    # Auto-adjust column widths
    for col in sheet.columns:
        max_length = max(len(str(cell.value)) if cell.value else 0 for cell in col)
        sheet.column_dimensions[get_column_letter(col[0].column)].width = max_length + 2

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    
    filename = f"test_{test_id}_results.xlsx"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    workbook.save(response)
    return response