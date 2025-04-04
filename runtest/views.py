from django.shortcuts import render, get_object_or_404
from .models import Test, Stimulus, Response, Configuration
from doctor.models import Doctor
from django.http import HttpResponse, Http404
# Create your views here.

# I'm writing sample_display as if it does one stimulus (so, 4 or 5 characters)
def sample_display(request,value): #<TEMPORARY>
    try:
        config = Configuration.objects.filter(test__id=value)
        stimulus = Stimulus.objects.all()[0] 
        if config.count() == 0:
            return HttpResponse(f"Test {value} does not exist")
        else:
            config = config[0]
            
            '''THIS SHOULD: cycle through all the characters, and call a function that
            displays each character *and* a separate function that speaks each character.
            I don't know how to have it do this repeatedly after a wait,
            so for now it just calls the character display function, once.'''
            return character_display(request, stimulus.sequence[0], config)

    except:
        raise Http404(f"Invalid input: {value}")


def character_display(request, character, config): #<TEMPORARY>
    return render(
        request,
        "runtest/character_display.html",
        {
            'character' : character,
            'font_size' : config.font_size,
            'font_type' : config.font_type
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



def start_test(request):
    return render(request, 'runtest/start_test.html')

def instructions(request):
    return render(request, 'runtest/instructions.html')

def practice_complete(request):
    return render(request, 'runtest/practice_complete.html')

def test_complete(request):
    return render(request, 'runtest/test_complete.html')

def alpha_button(request):
    return render(request, 'runtest/alpha_button.html')

def numeric_button(request):
    return render(request, 'runtest/numeric_button.html')