from unsloth import FastLanguageModel
from datasets import Dataset
from transformers import TrainingArguments, Trainer

# load base model
model, tokenizer = FastLanguageModel.from_pretrained(
    model_name="unsloth/mistral-7b-bnb-4bit",
    max_seq_length=2048,
    load_in_4bit=True,
)

model = FastLanguageModel.get_peft_model(
    model,
    r=16,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
    lora_alpha=16,
    lora_dropout=0,
)

# example dataset
data = [
    {
        "input": "Resume: Python dev with Django. Job: Backend developer requiring APIs.",
        "output": """# Resume

## Summary
Backend-focused Python developer skilled in Django and REST APIs.

## Skills
- Python
- Django
- REST APIs

## Experience
- Built scalable backend systems using Django
"""
    },
    {
        "input": "Resume: Frontend Angular dev. Job: React developer.",
        "output": """# Resume

## Summary
Frontend developer adaptable to React with strong UI skills.

## Skills
- JavaScript
- Angular
- React (learning)

## Projects
- Built SPA using Angular
"""
    }
]

dataset = Dataset.from_list(data)

def format_data(example):
    return {
        "text": f"""
### Instruction:
{example['input']}

### Response:
{example['output']}
"""
    }

dataset = dataset.map(format_data)

trainer = Trainer(
    model=model,
    train_dataset=dataset,
    args=TrainingArguments(
        per_device_train_batch_size=2,
        gradient_accumulation_steps=4,
        num_train_epochs=2,
        learning_rate=2e-4,
        fp16=True,
        logging_steps=5,
        output_dir="outputs",
    ),
)

trainer.train()

model.save_pretrained("resume_model")
tokenizer.save_pretrained("resume_model")