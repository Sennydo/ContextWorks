from docParse import return_context, temp_join_path
from googleCall import google_call, print_response


context = return_context(temp_join_path("sample.md"))
print(context)

response = google_call("What am i trying to do here?", context)
print(print_response(response))
