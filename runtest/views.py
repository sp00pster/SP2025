from django.shortcuts import redirect, render, get_object_or_404
from django.urls import reverse
from .models import Test, Stimulus, Response
from doctor.models import Doctor
from django.http import HttpResponse, Http404, JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

# I'm writing sample_display as if it does one stimulus (so, 4 or 5 characters)
def sample_display(request, value):
    try:
        test = Test.objects.get(id=value) # Since there is no configurations model anymore
        stimulus = Stimulus.objects.all()[0]  # Or get the appropriate stimulus
        
        '''THIS SHOULD: cycle through all the characters, and call a function that
        displays each character *and* a separate function that speaks each character.
        I don't know how to have it do this repeatedly after a wait,
        so for now it just calls the character display function, once.'''
        return character_display(request, stimulus.sequence[0], test)

    except Test.DoesNotExist:
        return HttpResponse(f"Test {value} does not exist") # Just in case
    except Exception as e:
        raise Http404(f"Invalid input: {value}. Error: {str(e)}")

# Adjusted since there is no configurations model anymore
def character_display(request, character, test):
    return render(
        request,
        "runtest/character_display.html",
        {
            'character': character,
            'font_size': test.font_size,
            'font_type': test.font_type,
            'language': test.language
        }
    )

def show_stimulus(request): #THIS USES THE SANDBOX TEMPLATE FOLDER
    stimulus = Stimulus.objects.all()[8] #<DEBUG> - for testing, grabs a stimulus
    return render(request, 'runtest/sandbox/show_stimulus.html',
                  {
                      'stimulus' : stimulus
                  }
    )

def show_stimuli(request): #THIS USES THE SANDBOX TEMPLATE FOLDER
    stimuli = Stimulus.objects.all()
    if (True): #<TODO>: cases for each section (digit practice, digit test, etc)
        section = "digit practice"
        stimuli = stimuli[0:2]
        return render(request, 'runtest/sandbox/show_stimuli.html',
                    {
                        'section' : section,
                        'stimuli' : stimuli
                    })

def create_test(request, doctor_username):
    doctor = get_object_or_404(Doctor, username=doctor_username)
    
    if request.method == 'POST':
        patient_age = request.POST.get('patient_age')
        language = request.POST.get('language')

        # Create the test
        new_test = Test.objects.create(
            doctor=doctor,
            patient_age=patient_age,
            language=language
        )

        # After creating the test, pass a success message
        success_message = "The test has been successfully created!"

        return render(request, 'runtest/create_test.html', {'doctor': doctor, 'success_message': success_message})
    
    return render(request, 'runtest/create_test.html', {'doctor': doctor})

def start_test(request, test_id):
    test = Test.objects.get(id=test_id)
    return render(request, 'runtest/start_test.html', {'test': test})

def configuration(request, test_id):
    test = get_object_or_404(Test, id=test_id)
    
    # Define options as lists of tuples
    languages = [
        ('English', 'English'),
        ('German', 'German')
    ]
    
    font_sizes = [
        ('small', 'Small'),
        ('medium', 'Medium'), 
        ('large', 'Large')
    ]
    
    font_types = [
        ('times', 'Times New Roman'),
        ('arial', 'Arial'),
        ('roboto', 'Roboto'),
        ('opendyslexic', 'OpenDyslexic')
    ]

    voices = [
        ('voice1', 'Voice 1'),
        ('voice2', 'Voice 2')
    ]
    
    if request.method == 'POST':
        test.language = request.POST.get('language', 'English')
        test.font_size = request.POST.get('font_size', 'medium')
        test.font_type = request.POST.get('font_type', 'arial')
        test.save()
        return redirect('runtest:instructions', test_id=test.id)
        
    return render(request, 'runtest/configuration.html', {
        'test': test,
        'language_choices': languages,
        'voice_choices': voices,
        'font_size_choices': font_sizes,
        'font_type_choices': font_types
    })
 
def instructions(request, test_id):
    test = get_object_or_404(Test, id=test_id)
    
    practice_completed = getattr(test, 'practice_completed', False)
    
    return render(request, 'runtest/instructions.html', {'test': test, 'practice_completed': practice_completed})

def practice(request, test_id):
    test = get_object_or_404(Test, id=test_id)
    Stimulus.objects.filter(test=test, is_practice=True).delete()
    
    # Create exactly 2 practice stimuli (1 digit, 1 mixed)
    Stimulus.create_random(test=test, is_practice=True, numbers_only=True, span=4)
    Stimulus.create_random(test=test, is_practice=True, numbers_only=False, span=4)
    
    # Set session phase to practice
    request.session[f'test_{test_id}_phase'] = 'practice'
    return redirect('runtest:countdown', test_id=test.id, stimulus_type='digit')

def test(request, test_id):
    test = get_object_or_404(Test, id=test_id)
    Stimulus.objects.filter(test=test, is_practice=False).delete()
    
    # Create 6 digit (3x4, 3x5)
    for span in [4]*3 + [5]*3:
        Stimulus.create_random(test=test, is_practice=False, numbers_only=True, span=span)
    
    # Create 6 mixed (3x4, 3x5)
    for span in [4]*3 + [5]*3:
        Stimulus.create_random(test=test, is_practice=False, numbers_only=False, span=span)
    
    return redirect('runtest:countdown', test_id=test.id, stimulus_type='digit')

def practice_complete(request, test_id):
    test = get_object_or_404(Test, id=test_id)
    test.practice_completed = True
    test.save()
    
    # Clear session phase
    if f'test_{test_id}_phase' in request.session:
        del request.session[f'test_{test_id}_phase']
    
    return render(request, 'runtest/practice_complete.html', {
        'test': test,
        'next_url': reverse('runtest:instructions', kwargs={'test_id': test.id})
    })

def test_complete(request, test_id):
    test = get_object_or_404(Test, id=test_id)
    test.test_completed = True
    test.save()
    
    # Clear session phase
    if f'test_{test_id}_phase' in request.session:
        del request.session[f'test_{test_id}_phase']
    
    return render(request, 'runtest/test_complete.html', {'test': test})

def alpha_button(request):
    return render(request, 'runtest/alpha_button.html')
  
def numeric_button(request):
    return render(request, 'runtest/numeric_button.html')

def countdown(request, test_id, stimulus_type):
    test = get_object_or_404(Test, id=test_id)
    
    # Determine phase
    is_practice = not test.practice_completed
    
    # Get first stimulus of requested type
    first_stimulus = Stimulus.objects.filter(
        test=test,
        numbers_only=(stimulus_type == 'digit'),
        is_practice=is_practice
    ).order_by('id').first()

    if not first_stimulus:
        return redirect('runtest:practice_complete' if is_practice else 'runtest:test_complete', 
                      test_id=test.id)
    
    return render(request, 'runtest/countdown.html', {
        'test': test,
        'first_stimulus_id': first_stimulus.id,
        'stimulus_type': stimulus_type
    })

def display_stimulus(request, test_id, stimulus_id):
    test = Test.objects.get(id=test_id)
    stimulus = Stimulus.objects.get(id=stimulus_id)
    return render(request, 'runtest/display_stimulus.html', {
        'test': test,
        'stimulus': stimulus
    })

from django.core.exceptions import ObjectDoesNotExist

def get_next_stimulus(test_id, current_stimulus_id, is_practice):
    """Helper function to get next stimulus in sequence"""
    try:
        current = Stimulus.objects.get(id=current_stimulus_id)
        
        # Get stimuli of same type (digit/mixed) and phase (practice/test)
        same_type = Stimulus.objects.filter(
            is_practice=is_practice,
            numbers_only=current.numbers_only
        ).order_by('id')
        
        # Try to get next in sequence
        next_stim = same_type.filter(id__gt=current.id).first()
        
        # If no more of current type, switch types if needed
        if not next_stim and is_practice and current.numbers_only:
            return Stimulus.objects.filter(
                is_practice=True,
                numbers_only=False
            ).order_by('id').first()
            
        return next_stim
        
    except ObjectDoesNotExist:
        return None

def next_stimulus(request, test_id, stimulus_id):
    test = get_object_or_404(Test, id=test_id)
    current = get_object_or_404(Stimulus, id=stimulus_id)
    
    # Get next stimulus in sequence
    next_stim = Stimulus.objects.filter(
        test=test,
        is_practice=current.is_practice,
        id__gt=current.id
    ).order_by('numbers_only', 'id').first()

    if next_stim:
        return redirect('runtest:countdown',
                      test_id=test.id,
                      stimulus_type='digit' if next_stim.numbers_only else 'mixed')
    
    # No more stimuli - complete phase
    if current.is_practice:
        test.practice_completed = True
        test.save()
        return redirect('runtest:practice_complete', test_id=test.id)
    else:
        return redirect('runtest:test_complete', test_id=test.id)

def collect_response(request, test_id, stimulus_id):
    test = Test.objects.get(id=test_id)
    stimulus = Stimulus.objects.get(id=stimulus_id)
    return render(request, 'runtest/collect_response.html', {
        'test': test,
        'stimulus': stimulus
    })

@csrf_exempt
def save_response(request, test_id, stimulus_id):
    if request.method == 'POST':
        try:
            print(f"Raw request body: {request.body}")  # Debug logging
            data = json.loads(request.body)
            print(f"Parsed data: {data}")  # Debug logging
            
            test = Test.objects.get(id=test_id)
            stimulus = Stimulus.objects.get(id=stimulus_id)
            
            # Handle empty latencies
            latencies = data.get('latencies', [])
            avg_latency = sum(latencies)/len(latencies) if latencies else 0.0
            
            response = Response.objects.create(
                stimulus=stimulus,
                test=test,
                response=''.join(data.get('response', [])),
                latencies=latencies,
                accuracy=calculate_accuracy(stimulus, ''.join(data.get('response', []))),
                avg_latency=avg_latency
            )
            print(f"Created response: {response}")  # Debug logging
            return JsonResponse({'status': 'success'})
        except Exception as e:
            print(f"Error saving response: {str(e)}")  # Debug logging
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return JsonResponse({'status': 'error', 'message': 'Invalid method'}, status=405)

def calculate_accuracy(stimulus, response):
    # Compare with ordered_sequence string
    return 1.0 if response == stimulus.ordered_sequence else 0.0

def next_page(request, test_id, stimulus_id):
    current_stimulus = Stimulus.objects.get(id=stimulus_id)
    test = Test.objects.get(id=test_id)
    
    # Determine what comes next
    if current_stimulus.is_practice:
        # Practice flow
        next_stimulus = Stimulus.objects.filter(
            numbers_only=current_stimulus.numbers_only,
            is_practice=True,
            id__gt=current_stimulus.id
        ).first()
        
        if not next_stimulus:
            # Check if we need to switch from digit to mixed practice
            if current_stimulus.numbers_only:
                next_stimulus = Stimulus.objects.filter(
                    numbers_only=False,
                    is_practice=True
                ).first()
                if next_stimulus:
                    return redirect('runtest:countdown', test_id=test.id, stimulus_type='mixed')
                else:
                    return redirect('runtest:practice_complete', test_id=test.id)
            else:
                return redirect('runtest:practice_complete', test_id=test.id)
        else:
            return redirect('runtest:countdown', test_id=test.id, 
                          stimulus_type='digit' if next_stimulus.numbers_only else 'mixed')
    else:
        # Actual test flow (similar logic but with is_practice=False)
        # Implement similar logic for the actual test
        pass