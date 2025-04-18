from django.shortcuts import redirect, render, get_object_or_404
from .models import Test, Stimulus, Response
from doctor.models import Doctor
from django.http import HttpResponse, Http404, HttpResponseForbidden
from django.utils import timezone
# Create your views here.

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

    if test.completed:
        return HttpResponseForbidden("This test has already been completed and cannot be retaken.")
    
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
    
    if request.method == 'POST':
        test.language = request.POST.get('language', 'English')
        test.font_size = request.POST.get('font_size', 'medium')
        test.font_type = request.POST.get('font_type', 'arial')
        test.save()
        return redirect('runtest:instructions', test_id=test.id)
        
    return render(request, 'runtest/configuration.html', {
        'test': test,
        'language_choices': languages,
        'font_size_choices': font_sizes,
        'font_type_choices': font_types
    })
 
def instructions(request, test_id):
    test = Test.objects.get(id=test_id)
    return render(request, 'runtest/instructions.html', {'test': test})

def practice(request, test_id):
    test = Test.objects.get(id=test_id)
    return render(request, 'runtest/practice.html', {'test': test})

def practice_complete(request, test_id):
    test = Test.objects.get(id=test_id)
    return render(request, 'runtest/practice_complete.html', {'test': test})

def test_complete(request, test_id):
    test = get_object_or_404(Test, id=test_id)

    if not test.end_time:
        test.end_time = timezone.now()
        test.completed = True
        test.save()

    return render(request, 'runtest/test_complete.html', {'test': test})
  
def alpha_button(request):
    return render(request, 'runtest/alpha_button.html')
  
def numeric_button(request):
    return render(request, 'runtest/numeric_button.html')

