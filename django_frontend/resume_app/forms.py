from django import forms

class ResumeGenerationForm(forms.Form):
    uploaded_resume = forms.FileField(
        label="Upload resume",
        required=True,
        widget=forms.ClearableFileInput(attrs={"accept": ".pdf,.doc,.docx,.txt", "class": "file-input"}),
    )
    job_description = forms.CharField(
        label="Job description",
        widget=forms.Textarea(
            attrs={
                "rows": 10,
                "placeholder": "Paste the job description here so the system can tailor the resume...",
                "class": "large-textarea",
            }
        ),
    )

class ChatForm(forms.Form):
    message = forms.CharField(
        label="Message",
        max_length=400,
        widget=forms.Textarea(
            attrs={
                "rows": 4,
                "placeholder": "Ask for resume tips, project help, or job application advice...",
                "class": "chat-textarea",
            }
        ),
    )
