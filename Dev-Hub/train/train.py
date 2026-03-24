# train.py
from transformers import TrainingArguments, Trainer
from datasets import Dataset
import evaluate

training_args = TrainingArguments(
    output_dir='./checkpoints',
    num_train_epochs=5,
    per_device_train_batch_size=32,
    per_device_eval_batch_size=64,
    warmup_ratio=0.1,
    weight_decay=0.01,
    learning_rate=2e-5,
    lr_scheduler_type='cosine',
    evaluation_strategy='epoch',
    save_strategy='epoch',
    load_best_model_at_end=True,
    metric_for_best_model='f1_macro',
    fp16=True,               # A100/V100 GPU
    dataloader_num_workers=4,
    logging_steps=100,
    report_to='wandb',
)

# Class weights to handle imbalance (FOMO is rarer)
class_weights = torch.tensor([1.0, 1.0, 1.0, 2.5])  # Higher for FOMO

def compute_metrics(eval_pred):
    metric = evaluate.load('f1')
    logits, labels = eval_pred
    preds = np.argmax(logits, axis=-1)
    return metric.compute(predictions=preds, references=labels, average='macro')
