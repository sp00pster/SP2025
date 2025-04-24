from django.shortcuts import redirect, render, get_object_or_404
from django.utils.safestring import mark_safe
from django.http import HttpResponse, HttpResponseForbidden, Http404, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.conf import settings
from .models import Test, Stimulus, Response
from doctor.models import Doctor
import json, os
from .models import Test, Stimulus, Response, Result
from doctor.models import Doctor
from django.db import models

PHASE_CONFIG = {
    "practice_digit": {
        "min_id": 0,
        "max_id": 1,
        "complete_view": "practice_digits_complete",
    },
    "test_digit": {"min_id": 2, "max_id": 7, "complete_view": "test_digits_complete"},
    "practice_mixed": {
        "min_id": 8,
        "max_id": 9,
        "complete_view": "practice_mixed_complete",
    },
    "test_mixed": {"min_id": 10, "max_id": 15, "complete_view": "test_complete"},
}


def calculate_accuracy(stimulus, response):
    try:
        # Convert both to lists for comparison
        response_list = json.loads(response.replace("'", '"'))
        ordered_sequence = json.loads(stimulus.ordered_sequence.replace("'", '"'))

        # Compare the sequences
        return 1.0 if response_list == ordered_sequence else 0.0
    except Exception as e:
        print(f"Error calculating accuracy: {e}")
        return 0.0


def collect_response(request, test_id, stimulus_id):
    test = get_object_or_404(Test, id=test_id)
    stimulus = get_object_or_404(Stimulus, id=stimulus_id)

    return render(
        request, "runtest/collect_response.html", {"test": test, "stimulus": stimulus}
    )


def configuration(request, test_id):
    test = get_object_or_404(Test, id=test_id)
    languages = [("English", "English"), ("German", "German")]
    font_sizes = [("small", "Small"), ("medium", "Medium"), ("large", "Large")]
    font_types = [
        ("times", "Times New Roman"),
        ("arial", "Arial"),
        ("roboto", "Roboto"),
        ("opendyslexic", "OpenDyslexic"),
    ]
    voices = [("voice1", "Voice 1"), ("voice2", "Voice 2")]

    if request.method == "POST":
        test.language = request.POST.get("language", "English")
        test.font_size = request.POST.get("font_size", "medium")
        test.font_type = request.POST.get("font_type", "arial")
        test.auto_voice = request.POST.get("auto_voice", "false") == "true"
        test.save()
        return redirect("runtest:instructions", test_id=test.id)

    return render(
        request,
        "runtest/configuration.html",
        {
            "test": test,
            "language_choices": languages,
            "voice_choices": voices,
            "font_size_choices": font_sizes,
            "font_type_choices": font_types,
        },
    )


def countdown(request, test_id, phase):
    test = get_object_or_404(Test, id=test_id)

    if phase not in PHASE_CONFIG:
        raise Http404("Invalid test phase")

    phase_settings = PHASE_CONFIG[phase]
    min_id = phase_settings["min_id"]
    max_id = phase_settings["max_id"]
    complete_view = phase_settings["complete_view"]

    first_stimulus = (
        Stimulus.objects.filter(id__gte=min_id, id__lte=max_id).order_by("id").first()
    )

    if not first_stimulus:
        return redirect(f"runtest:{complete_view}", test_id=test.id)

    return render(
        request,
        "runtest/countdown.html",
        {"test": test, "first_stimulus_id": first_stimulus.id, "phase": phase},
    )


def create_test(request, doctor_username):
    doctor = get_object_or_404(Doctor, username=doctor_username)
    if request.method == "POST":
        new_test = Test.objects.create(
            doctor=doctor,
            patient_age=request.POST.get("patient_age"),
            language=request.POST.get("language"),
        )

        return render(
            request,
            "runtest/create_test.html",
            {"doctor": doctor, "success_message": "Test created successfully!"},
        )

    return render(request, "runtest/create_test.html", {"doctor": doctor})


def display_stimulus(request, test_id, stimulus_id):
    test = get_object_or_404(Test, id=test_id)
    stimulus = get_object_or_404(Stimulus, id=stimulus_id)

    try:
        sequence = json.loads(stimulus.sequence.replace("'", '"'))

        clean_sequence = mark_safe(json.dumps(sequence))
    except json.JSONDecodeError:
        clean_sequence = mark_safe("[]")

    return render(
        request,
        "runtest/display_stimulus.html",
        {"test": test, "stimulus": stimulus, "clean_sequence": clean_sequence},
    )


def get_next_phase(current_phase):
    phase_order = ["practice_digit", "test_digit", "practice_mixed", "test_mixed"]
    try:
        return phase_order[phase_order.index(current_phase) + 1]
    except (ValueError, IndexError):
        return None


def instructions(request, test_id):
    test = get_object_or_404(Test, id=test_id)

    return render(
        request,
        "runtest/instructions.html",
        {
            "test": test,
        },
    )


def next_stimulus(request, test_id, stimulus_id):
    test = get_object_or_404(Test, id=test_id)
    current = get_object_or_404(Stimulus, id=stimulus_id)

    current_phase = None
    for phase, config in PHASE_CONFIG.items():
        if config["min_id"] <= current.id <= config["max_id"]:
            current_phase = phase
            break

    if not current_phase:
        return redirect("runtest:test_complete", test_id=test.id)

    next_stim = Stimulus.objects.filter(
        id__gt=current.id, id__lte=PHASE_CONFIG[current_phase]["max_id"]
    ).first()

    if next_stim:
        return redirect(
            "runtest:display_stimulus", test_id=test.id, stimulus_id=next_stim.id
        )

    return redirect(
        f'runtest:{PHASE_CONFIG[current_phase]["complete_view"]}', test_id=test.id
    )


def practice(request, test_id):
    test = get_object_or_404(Test, id=test_id)

    return redirect("runtest:countdown", test_id=test.id, phase="practice_digit")


def practice_digits_complete(request, test_id):
    test = get_object_or_404(Test, id=test_id)

    return render(request, "runtest/practice_digits_complete.html", {"test": test})


def practice_mixed_complete(request, test_id):
    test = get_object_or_404(Test, id=test_id)

    return render(request, "runtest/practice_mixed_complete.html", {"test": test})


@csrf_exempt
def save_response(request, test_id, stimulus_id):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            test = Test.objects.get(id=test_id)
            stimulus = Stimulus.objects.get(id=stimulus_id)

            response_data = data.get("response", [])
            response_str = json.dumps(response_data)

            is_correct = calculate_accuracy(stimulus, response_str)

            response = Response.objects.create(
                stimulus=stimulus,
                test=test,
                response=response_str,
                latencies=data.get("latencies", []),
                accuracy=is_correct,
                avg_latency=(
                    sum(data.get("latencies", [])) / len(data.get("latencies", []))
                    if data.get("latencies")
                    else 0.0
                ),
                correct_percentage=is_correct * 100,
            )

            return JsonResponse({"status": "success"})

        except Exception as e:
            print(f"Error saving response: {e}")  # Add debug print
            return JsonResponse({"status": "error", "message": str(e)}, status=400)

    return JsonResponse({"status": "error", "message": "Invalid method"}, status=405)


def start_test(request, test_id):
    test = get_object_or_404(Test, id=test_id)

    if test.completed:
        return HttpResponseForbidden(
            "This test has already been completed and cannot be retaken."
        )

    return render(request, "runtest/start_test.html", {"test": test})


def test(request, test_id):
    test = get_object_or_404(Test, id=test_id)

    return redirect("runtest:countdown", test_id=test.id, phase="test_digit")


def test_complete(request, test_id):
    test = get_object_or_404(Test, id=test_id)

    if not test.end_time:
        test.end_time = timezone.now()
        test.completed = True
        test.save()

        # Exporting the test results to JSON
        stimuli = Stimulus.objects.filter(is_practice=False).order_by("id")
        stimulus_data = []

        for stimulus in stimuli:
            response_obj = Response.objects.filter(test=test, stimulus=stimulus).first()
            latencies = response_obj.latencies if response_obj else []
            user_response = response_obj.response if response_obj else ""
            is_correct = user_response == stimulus.ordered_sequence
            avg_latency = response_obj.avg_latency if response_obj else None

            # Collecting data for each stimulus
            stimulus_data.append(
                {
                    "id": stimulus.id,
                    "numbers_only": stimulus.numbers_only,
                    "span": stimulus.span,
                    "is_practice": stimulus.is_practice,
                    "sequence": stimulus.sequence,
                    "correct_response": stimulus.ordered_sequence,
                    "user_response": user_response,
                    "is_correct": is_correct,
                    "latencies": latencies,
                    "avg_latency": avg_latency,
                }
            )

        # Create the directory if it doesn't exist
        output_dir = os.path.join(settings.BASE_DIR, "exported_json")
        os.makedirs(output_dir, exist_ok=True)

        # Save the JSON file
        file_path = os.path.join(output_dir, f"test_{test_id}_stimuli.json")
        with open(file_path, "w") as json_file:
            json.dump(stimulus_data, json_file, indent=2)

    return render(request, "runtest/test_complete.html", {"test": test})


def test_digits_complete(request, test_id):
    test = get_object_or_404(Test, id=test_id)

    return render(request, "runtest/test_digits_complete.html", {"test": test})


def results_summary(request, test_id):
    test = get_object_or_404(Test, id=test_id)

    stimuli = Stimulus.objects.filter(is_practice=False).order_by("id")
    results = []

    for stimulus in stimuli:
        response_obj = Response.objects.filter(test=test, stimulus=stimulus).first()
        user_response = response_obj.response if response_obj else ""
        is_correct = user_response == stimulus.ordered_sequence
        avg_latency = response_obj.avg_latency if response_obj else None
        
        if response_obj:
            results.append(
                {
                    "id": stimulus.id,
                    "numbers_only": stimulus.numbers_only,
                    "span": stimulus.span,
                    "is_practice": stimulus.is_practice,
                    "sequence": stimulus.sequence,
                    "correct_response": stimulus.ordered_sequence,
                    "user_response": user_response,
                    "is_correct": is_correct,
                    "avg_latency": avg_latency,
                }
            )

    return render(
        request, "runtest/results_summary.html", {"test": test, "results": results}
    )