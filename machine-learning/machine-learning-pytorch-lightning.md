---
name: machine-learning-pytorch-lightning
description: "Deep learning framework (PyTorch Lightning / lightning package). Organize PyTorch code into LightningModules, configure Trainers for multi-GPU/TPU, implement data pipelines, callbacks, logging (W&B, TensorBoard, MLflow), distributed training (DDP, FSDP, DeepSpeed), for scalable neural network training."
relations: "agent-platforms-get-available-resources, agent-platforms-modal, bioimaging-pathml, data-science-optimize-for-gpu, healthcare-ai-pyhealth, machine-learning-hugging-science, machine-learning-transformers"
metadata:
  category: "machine-learning"
  display-name: "PyTorch Lightning"
  source-file: "machine-learning/machine-learning-pytorch-lightning.md"
  updated: "2026-10-20"
  color: "#047857"
  vibe: "Deep learning framework (PyTorch Lightning / lightning package)."
---

# PyTorch Lightning

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize machine-learning-pytorch-lightning --output /tmp/machine-learning-pytorch-lightning-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Overview

PyTorch Lightning is a deep learning framework that organizes PyTorch code to eliminate boilerplate while maintaining full flexibility. Automate training workflows, multi-device orchestration, and implement best practices for neural network training and scaling across multiple GPUs/TPUs.

**Reviewed release:** [Lightning 2.6.6](https://github.com/Lightning-AI/pytorch-lightning/releases/tag/2.6.6), including its checkpoint-loading security fixes. CPU tests use Python 3.11, Torch 2.14.1 and Lightning 2.6.6. Use `import lightning as L` with the `lightning` distribution. The alternative `pytorch-lightning` distribution exposes `import pytorch_lightning as pl`; do not mix class namespaces within one application. GPU, TPU, multi-node and online logger examples are source-verified illustrations, not executed training validation.

## Installation

```bash
uv pip install "lightning==2.6.6"
```

Optional extras:

```bash
uv pip install "lightning[extra]==2.6.6"    # loggers, strategies, etc.
uv pip install wandb mlflow        # specific loggers as needed
```

## When to Use This Skill

This skill should be used when:
- Building, training, or deploying neural networks using PyTorch Lightning
- Organizing PyTorch code into LightningModules
- Configuring Trainers for multi-GPU/TPU training
- Implementing data pipelines with LightningDataModules
- Working with callbacks, logging, and distributed training strategies (DDP, FSDP, DeepSpeed)
- Structuring deep learning projects professionally

## Core Capabilities

### 1. LightningModule - Model Definition

Organize PyTorch models into six logical sections:

1. **Initialization** - `__init__()` and `setup()`
2. **Training Loop** - `training_step(batch, batch_idx)`
3. **Validation Loop** - `validation_step(batch, batch_idx)`
4. **Test Loop** - `test_step(batch, batch_idx)`
5. **Prediction** - `predict_step(batch, batch_idx)`
6. **Optimizer Configuration** - `configure_optimizers()`

**Quick template reference:** See `scripts/template_lightning_module.py` for a complete boilerplate.

**Detailed documentation:** Read `references/lightning_module.md` for comprehensive method documentation, hooks, properties, and best practices.

### 2. Trainer - Training Automation

The Trainer automates the training loop, device management, gradient operations, and callbacks. Key features:

- Multi-GPU/TPU support with strategy selection (DDP, FSDP, DeepSpeed)
- Automatic mixed precision training
- Gradient accumulation and clipping
- Checkpointing and early stopping
- Progress bars and logging

**Quick setup reference:** See `scripts/quick_trainer_setup.py` for common Trainer configurations.

**Detailed documentation:** Read `references/trainer.md` for all parameters, methods, and configuration options.

### 3. LightningDataModule - Data Pipeline Organization

Encapsulate all data processing steps in a reusable class:

1. `prepare_data()` - Download/cache on local rank zero per node by default; use global rank zero with shared storage when configured
2. `setup()` - Create datasets and apply transforms (per-GPU)
3. `train_dataloader()` - Return training DataLoader
4. `val_dataloader()` - Return validation DataLoader
5. `test_dataloader()` - Return test DataLoader

**Quick template reference:** See `scripts/template_datamodule.py` for a complete boilerplate.

**Detailed documentation:** Read `references/data_module.md` for method details and usage patterns.

### 4. Callbacks - Extensible Training Logic

Add custom functionality at specific training hooks without modifying your LightningModule. Built-in callbacks include:

- **ModelCheckpoint** - Save best/latest models
- **EarlyStopping** - Stop when metrics plateau
- **LearningRateMonitor** - Track LR scheduler changes
- **BatchSizeFinder** - Auto-determine optimal batch size

**Detailed documentation:** Read `references/callbacks.md` for built-in callbacks and custom callback creation.

### 5. Logging - Experiment Tracking

Integrate with multiple logging platforms:

- CSV locally; TensorBoard is the default only when its optional package is installed
- Weights & Biases (WandbLogger)
- MLflow (MLFlowLogger)
- Comet (CometLogger)
- CSV (CSVLogger)

`NeptuneLogger` was removed in Lightning 2.6.4; the Neptune service shut down March 5, 2026. The bundled helpers use local CSV logging; cloud tracking and model artifact uploads require an intentional choice.

Log metrics with `self.log("metric_name", value)` in supported LightningModule hooks; specify epoch/step reduction and batch size when they matter.

**Detailed documentation:** Read `references/logging.md` for logger setup and configuration.

### 6. Distributed Training - Scale to Multiple Devices

Choose the right strategy based on model size:

- **DDP** - When each device can hold the full model, optimizer state and activations
- **FSDP** - When sharding training state addresses measured memory pressure
- **DeepSpeed** - When its ZeRO/offload features fit the measured workload and CUDA stack

Choose from peak memory and throughput measurements, not a fixed parameter-count threshold.

Configure with: `Trainer(strategy="ddp", accelerator="gpu", devices=4)`

**Detailed documentation:** Read `references/distributed_training.md` for strategy comparison and configuration.

### 7. Best Practices

- Device agnostic code - Use `self.device` instead of `.cuda()`
- Hyperparameter saving - Use `self.save_hyperparameters()` in `__init__()`
- Metric logging - For scalar tensors, cross-device reduction requires `self.log(..., sync_dist=True)`; the default is `False`. Have all ranks participate in synchronized calls. For non-additive metrics such as AUROC, use a stateful TorchMetrics object with its own distributed synchronization instead of averaging per-rank AUROCs. See the [Lightning logging contract](https://lightning.ai/docs/pytorch/stable/extensions/logging.html) and [TorchMetrics integration](https://lightning.ai/docs/torchmetrics/stable/pages/lightning.html).
- Reproducibility - Use `seed_everything()` and `Trainer(deterministic=True)`
- Debugging - Use `Trainer(fast_dev_run=True)` to test with 1 batch

**Detailed documentation:** Read `references/best_practices.md` for common patterns and pitfalls.

## Quick Workflow

Copy the three scripts into a working directory, then run this CPU smoke there:

```python
import lightning as L
from template_datamodule import TemplateDataModule
from template_lightning_module import TemplateLightningModule
from quick_trainer_setup import production_single_gpu_trainer

L.seed_everything(42, workers=True)
model = TemplateLightningModule(hidden_dim=16)
dm = TemplateDataModule(num_samples=64, batch_size=8, num_workers=0)
trainer = production_single_gpu_trainer(
    max_epochs=1, accelerator="cpu", precision="32-true",
    log_dir="logs", checkpoint_dir="checkpoints",
)
trainer.fit(model, datamodule=dm)
trainer.test(model, datamodule=dm, ckpt_path="best", weights_only=True)
```

The synthetic vectors match the model input and use separate validation
transforms and held-out test generation. Random labels test mechanics only.
All helpers monitor `val/loss`. Use a fresh model/Trainer plus
`fit(..., ckpt_path=path, weights_only=True)` to resume full training state;
`load_from_checkpoint` alone loads a model. A normal short fit checks callbacks
and checkpoints; `fast_dev_run` disables much of that behavior.

For real science, split independent subjects/groups/time periods before fitting
preprocessing, preserve split IDs, and reserve test data from model selection.
Final DDP evaluation can duplicate padded samples: use one device for exact
sample coverage or validate a nonduplicating distributed evaluator.

## Resources

### scripts/
Executable Python templates for common PyTorch Lightning patterns:

- `template_lightning_module.py` - Complete LightningModule boilerplate
- `template_datamodule.py` - Complete LightningDataModule boilerplate
- `quick_trainer_setup.py` - Common Trainer configuration examples

### references/
Detailed documentation for each PyTorch Lightning component:

- `lightning_module.md` - Comprehensive LightningModule guide (methods, hooks, properties)
- `trainer.md` - Trainer configuration and parameters
- `data_module.md` - LightningDataModule patterns and methods
- `callbacks.md` - Built-in and custom callbacks
- `logging.md` - Logger integrations and usage
- `distributed_training.md` - DDP, FSDP, DeepSpeed comparison and setup
- `best_practices.md` - Common patterns, tips, and pitfalls


## Runtime notes

### Environment and dependencies

Requires Python 3.10+ with lightning 2.6.6 and compatible PyTorch. CPU examples need no network after installation. CUDA/DDP/FSDP/DeepSpeed need suitable hardware; optional loggers require separate packages and online services need credentials/network.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/best_practices.md`](#resource-e86ebfb9609d7e75)
- [`references/callbacks.md`](#resource-6fa06bc6205e06fc)
- [`references/data_module.md`](#resource-e3de6907eb8f1f8a)
- [`references/distributed_training.md`](#resource-bbef46420e1ecc2d)
- [`references/lightning_module.md`](#resource-72407f46f89c926f)
- [`references/logging.md`](#resource-fe7b46caff2f1f1e)
- [`references/trainer.md`](#resource-cfaf6032b305828b)
- [`scripts/quick_trainer_setup.py`](#resource-466df9e4d6f554cd)
- [`scripts/template_datamodule.py`](#resource-df05201465585715)
- [`scripts/template_lightning_module.py`](#resource-6ef45ba853b354b8)

<a id="resource-e86ebfb9609d7e75"></a>

### `references/best_practices.md`

<!-- embedded-resource: {"path":"references/best_practices.md","encoding":"utf-8","bytes":5303,"sha256":"e99b13ebdd43b702b6e1fc9732a85ea2ee153c16377c7f216a3433a0cd81d325"} -->
````markdown
# Scientific training validation

Applies to the Lightning 2.6.6 templates. These checks complement the exact
contracts in [LightningModule](lightning_module.md), [DataModule](data_module.md),
[Trainer](trainer.md), [callbacks](callbacks.md), [logging](logging.md), and
[distributed training](distributed_training.md).

## Before a real fit

1. Identify the unit of independence (patient, animal, experimental batch, time,
   site). Split those units before preprocessing or augmentation; record sample
   IDs and data versions. Use the validation set for model selection and preserve
   the test set for the prespecified final comparison.
2. Assert shape, dtype, label range, class support, finite values and sample
   counts. Check that the module and DataModule agree: the bundled pair uses
   784-feature vectors, ten classes, and random synthetic labels.
3. Call `L.seed_everything(seed, workers=True)` before constructing the model and
   data. Seed separate NumPy Generator instances explicitly if used; the global
   seed does not retroactively seed existing generators. Save the software and
   hardware configuration, split provenance and all model-selection decisions.
4. Run a CPU `fast_dev_run` to check basic plumbing, then a short normal fit with
   checkpointing and a local logger. Fast dev runs suppress important callbacks
   and cannot establish recoverability.
5. Check that loss is finite and parameters change. Overfit a small subset to
   test capacity, but do not use its validation metrics to claim generalization.
   Test an uneven final batch so reductions cannot hide a mean-of-means bug.

## Reproducibility and resume

Use deterministic algorithms where feasible, with `benchmark=False`, while
recording unsupported operations. PyTorch does not guarantee identical results
across versions/platforms or CPU/GPU even with the same seed. Full precision
alone does not establish determinism. Test repeatability with the same stack
and quantify variability across seeds for scientific comparisons.

A full Lightning checkpoint restores weights, optimizer/scheduler, loop,
callback and DataModule state. It does not by itself establish bitwise resume
for stochastic workers, arbitrary iterable streams, changed datasets or device
counts. An RNG snapshot needs all relevant generators/devices and must be
restored at the right lifecycle point; a naive NumPy tuple added to a checkpoint
may also be incompatible with restricted deserialization. Prefer simple tensor
and primitive checkpoint state and explicit data/split provenance.

The bundled DataModule deliberately rebuilds existing splits after state
restoration because Lightning calls `setup` before `load_state_dict`. For real
streaming data, implement and validate cursor/sampler state separately. Compare
an interrupted run with an uninterrupted control if exact continuation matters.
A resume smoke that increments global_step is narrower evidence.

Use the best **validation-selected** checkpoint explicitly for final testing.
Passing the final in-memory model to `test(model)` evaluates those final weights,
not necessarily the best checkpoint. Inspect early-stopping check counts, final
sample count and the actual checkpoint path in the output record.

## Numeric and performance checks

- Let Lightning move the model and ordinary batches to the selected device.
  Create new tensors on `self.device` or with `x.new_*`; register persistent
  non-parameter tensors as buffers. Explicit `.cpu()` is appropriate when
  exporting detached results, not as a blanket forbidden operation.
- Let Trainer precision manage mixed precision; do not manually cast the entire
  model to BF16 while claiming FP32 master-weight mixed precision. Compare loss,
  gradients and final scientific metrics to a full-precision baseline.
- Inspect unscaled gradients in `on_before_optimizer_step`. Configure clipping
  through Trainer in automatic optimization; manually clip only when managing
  manual optimization. `clip_grad_norm_` mutates gradients.
- Detach retained outputs and clear them at epoch end. `torch.cuda.empty_cache()`
  releases unused cached blocks, not live tensors, and is not a routine cure for
  retained computation graphs. Profile before adding cache clearing or workers.
- Gradient accumulation changes optimizer-step counts; use
  `trainer.estimated_stepping_batches` for step schedules, and account for partial
  windows. BatchSizeFinder tests memory capacity, not convergence or a suitable
  statistical batch size.
- Disable augmentation for evaluation, keep dropout/batch normalization in eval
  mode, and use inference/no-grad contexts. For derivatives in evaluation, use
  `inference_mode=False` and explicitly enable gradients.

## Report the evidence

Record split IDs, preprocessing fit scope, seed(s), package/hardware versions,
checkpoint path, monitor, stopping rule, effective batch, metric definition,
sample count and uncertainty. Separate CPU hook/checkpoint tests from actual
GPU or distributed execution. A successful fit on random labels only establishes
that the templates compose; it is not a performance benchmark.

Source: [PyTorch reproducibility](https://docs.pytorch.org/docs/2.14/notes/randomness.html)
and the release-specific Lightning sources linked in the component references.

````

<a id="resource-6fa06bc6205e06fc"></a>

### `references/callbacks.md`

<!-- embedded-resource: {"path":"references/callbacks.md","encoding":"utf-8","bytes":5543,"sha256":"84801cfe2ba309afc8b5a3a13a2a752ae9b0cd98617771fe29551dd7201e21a3"} -->
````markdown
# Callback contracts

Targets Lightning 2.6.6. Examples below with project model/data names are
illustrative; CPU tests exercise checkpoint, early-stopping, learning-rate,
prediction and state-restoration hooks.

## Built-in callbacks

```python
from lightning.pytorch.callbacks import ModelCheckpoint, EarlyStopping, LearningRateMonitor
from lightning.pytorch.loggers import CSVLogger

checkpoint = ModelCheckpoint(
    dirpath="checkpoints",
    filename="epoch-{epoch:02d}-step-{step:06d}",
    auto_insert_metric_name=False,
    monitor="val/loss", mode="min", save_top_k=3, save_last=True,
)
callbacks = [checkpoint, EarlyStopping(monitor="val/loss", patience=10),
             LearningRateMonitor(logging_interval="step")]
trainer = L.Trainer(callbacks=callbacks, logger=CSVLogger("logs"))
```

`save_top_k > 1` requires a monitor. `save_top_k=-1` retains all snapshots.
`save_last=True` updates at the callback's save events; it is not a guarantee
against sudden process termination. Use the returned `best_model_path`,
`last_model_path`, and `best_k_models` instead of guessing a directory. A slash
in a metric name can create nested paths when automatically inserted into a
filename; the example uses epoch/step and disables metric-name insertion.
Align saving with fresh validation metrics. `every_n_train_steps`,
`train_time_interval`, and `every_n_epochs` are mutually exclusive triggers;
step-based monitoring may defer saving until validation makes the metric
available. `save_on_exception=True` is available in 2.6.6, but cannot catch an
uninterruptible host kill.

EarlyStopping `patience` counts **checks with no improvement**, not epochs.
Changing validation frequency changes how long it waits. It defaults to
`strict=True` and checks finite values. Validation losses logged only during
sanity checking cannot drive regular checkpoint/early-stop decisions.

LearningRateMonitor needs an enabled logger. DeviceStatsMonitor reports
backend-dependent metrics; CPU monitoring needs `psutil`. RichProgressBar and
RichModelSummary need `rich`. Do not promise identical GPU/CPU/TPU metric names.
Timer accepts a duration string, `timedelta` or dict and `interval="step"` or
`"epoch"`; `"batch"` is not valid.

For scheduled accumulation:

```python
from lightning.pytorch.callbacks import GradientAccumulationScheduler
trainer = L.Trainer(callbacks=[
    GradientAccumulationScheduler(scheduling={0: 4, 5: 2}),
])
```

This is for automatic optimization and is not supported by every strategy.
BatchSizeFinder or `Tuner.scale_batch_size` probes a batch-size attribute on the
model/DataModule; it does not discover a scientifically optimal batch size. It
needs representative data and spare memory, and tuning support depends on the
strategy. Prefer the built-in `Tuner.lr_find` to a homemade callback that leaves
changed weights/LR behind. StochasticWeightAveraging changes model averaging
and the learning-rate schedule: validate its effect and batch-normalization
statistics for the actual model.

## Custom state and hooks

```python
from lightning.pytorch.callbacks import Callback

class BatchCounter(Callback):
    def __init__(self):
        self.count = 0

    @property
    def state_key(self):
        return "batch-counter"

    def on_train_batch_end(self, trainer, pl_module, outputs, batch, batch_idx):
        self.count += 1

    def state_dict(self):
        return {"count": self.count}

    def load_state_dict(self, state_dict):
        self.count = state_dict["count"]
```

Give differently configured instances unique `state_key` values. Pass callbacks
to the resumed Trainer to restore their state. `on_save_checkpoint` and
`on_load_checkpoint` are notification hooks; persistent callback state belongs
in `state_dict`/`load_state_dict`.

- Setup/teardown: `setup(trainer, pl_module, stage)` and `teardown(...)`, including
  standalone validation.
- Train batches: `on_train_batch_end(trainer, pl_module, outputs, batch, batch_idx)`.
- Evaluation/prediction batches additionally accept `dataloader_idx=0`, e.g.
  `on_predict_batch_end(trainer, pl_module, outputs, batch, batch_idx, dataloader_idx=0)`.
- Inspect unscaled accumulated gradients at
  `on_before_optimizer_step(trainer, pl_module, optimizer)`.
- Exceptions: `on_exception(trainer, pl_module, exception)`.

Do not include sanity-validation metrics in an experiment report: check
`trainer.sanity_checking`. Detach/copy values when retaining metric snapshots.
Callbacks generally follow registration order, with documented exceptions such
as ModelCheckpoint running last; design independent callbacks instead of
relying on incidental ordering.

For distributed checkpointing call `trainer.save_checkpoint` on every rank:
strategies may need collectives. For prediction, write bounded CPU batches to
rank-specific files using BasePredictionWriter; concatenate by stable sample ID
and verify duplicates/missing samples. Do not let every rank overwrite the same
file, or assume rank zero's local predictions include all other ranks.

Sources: [callback hook signatures](https://github.com/Lightning-AI/pytorch-lightning/blob/2.6.6/src/lightning/pytorch/callbacks/callback.py),
[ModelCheckpoint](https://github.com/Lightning-AI/pytorch-lightning/blob/2.6.6/src/lightning/pytorch/callbacks/model_checkpoint.py),
[EarlyStopping](https://github.com/Lightning-AI/pytorch-lightning/blob/2.6.6/src/lightning/pytorch/callbacks/early_stopping.py),
[Timer](https://github.com/Lightning-AI/pytorch-lightning/blob/2.6.6/src/lightning/pytorch/callbacks/timer.py).

````

<a id="resource-e3de6907eb8f1f8a"></a>

### `references/data_module.md`

<!-- embedded-resource: {"path":"references/data_module.md","encoding":"utf-8","bytes":5430,"sha256":"be42f4a16a8898257834cd893f61977a6f8270828e7cae1b67dbc23a01a15549"} -->
````markdown
# LightningDataModule and evaluation data

Reviewed against Lightning 2.6.6. Use the executable
[`template_datamodule.py`](../scripts/template_datamodule.py) as the complete
example; project-specific fragments below are illustrative.

## Lifecycle

- `prepare_data()` downloads/processes durable data without assigning state that
  other processes need. By default `prepare_data_per_node=True` calls it on local
  rank zero **on each node**, not once globally. With shared storage and
  `prepare_data_per_node=False`, only global rank zero prepares it. Make it
  idempotent: different Trainer calls/jobs may prepare again.
- Lightning places a barrier before `setup(stage)`. `setup` runs in every
  process; assign datasets, splits and transforms here.
- Handle `"fit"`, `"validate"`, `"test"`, and `"predict"` explicitly. A
  DataModule that creates validation only for `"fit"` breaks standalone
  `trainer.validate(model, datamodule=dm)`.
- `train_dataloader`, `val_dataloader`, `test_dataloader`, and
  `predict_dataloader` return loaders for the corresponding initialized dataset.
  `teardown(stage)` releases resources when that stage ends.

The bundled example generates small deterministic `(784,)` float32 vectors and
int64 labels in `[0, 10)`, matching the model template. Its train/validation
indices are disjoint, and its synthetic test/predict data use separate seeds.
It is a mechanics test with random labels, not a scientifically meaningful
benchmark or a replacement for real held-out subject IDs.

## Prevent leakage

A `random_split` returns Subsets sharing one underlying dataset. Assigning
`val_subset.dataset.transform = evaluation_transform` also changes training;
leaving it unchanged applies training augmentation to validation. Use independent
dataset views over identical sample IDs with separate transforms, as in the
bundled example. Seed the split explicitly so all ranks use the same indices.
Fit normalization, feature selection, token vocabularies, and imputation on the
training partition only. Split patients/subjects/sites/time periods before
windowing or augmentation when observations are correlated.

For cross-validation, create a **fresh model, optimizer, callbacks, and Trainer
for every fold**. Never reuse the fitted model across folds. Preserve every
sample in exactly one validation fold, including the remainder when the count is
not divisible by the fold count. Record indices and seed; use grouped,
stratified, or temporal folds appropriate to the scientific question.

## Loaders and distributed sampling

```python
return DataLoader(
    self.train_dataset,
    batch_size=self.hparams.batch_size,
    shuffle=True,
    num_workers=self.hparams.num_workers,
    persistent_workers=self.hparams.num_workers > 0,
    pin_memory=self.hparams.pin_memory,
    drop_last=False,
)
```

Start with zero workers for a portable smoke test. Tune workers on the actual
host. `persistent_workers=True` requires positive `num_workers`; CUDA pinned
memory is an optimization to measure, not a requirement on CPU/MPS. Evaluation
loaders normally use `shuffle=False, drop_last=False`. Dropping a training tail
is a deliberate tradeoff (e.g. batch normalization), not a universal default.

Lightning injects `DistributedSampler` for map-style datasets when the strategy
needs it and `use_distributed_sampler=True` (default). It preserves an existing
distributed sampler. If using a custom sharder, set that flag false and handle
rank/worker partitioning and epoch reseeding yourself. Iterable datasets are not
automatically sharded. DDP evaluation samplers can pad with duplicate samples;
final exact evaluation should use a separate one-device Trainer or a verified
nonduplicating distributed evaluation design.

For multiple validation loaders, return a list, implement
`validation_step(self, batch, batch_idx, dataloader_idx=0)`, and keep metric states
separate. Lightning normally appends `/dataloader_idx_0`, etc.; callback monitor
keys must match the resulting names. A dict does not create custom metric names.

## Transfer and checkpoint state

`transfer_batch_to_device(batch, device, dataloader_idx)` supports custom batch
objects; delegate to `super()` for standard structures. Use
`on_before_batch_transfer` for processing before the device move and
`on_after_batch_transfer` afterward (the selected device can be CPU). Guard
training-only augmentation with `self.trainer.training` so it cannot alter
validation/test/prediction.

Lightning restores `DataModule.load_state_dict` **after** `setup` during a normal
fit resume. Changing a saved fold/seed/ratio in `load_state_dict` must rebuild any
already-created datasets; simply updating an attribute leaves stale splits.
The template restores seed, count and ratio and rebuilds active views. With real
data, persist stable split IDs plus dataset/preprocessing version and reject
incompatible input data. DataModule state does not automatically recover a
stream's cursor or arbitrary worker RNG state.

Sources: [DataModule lifecycle guide](https://github.com/Lightning-AI/pytorch-lightning/blob/2.6.6/docs/source-pytorch/data/datamodule.rst),
[Trainer setup and restoration order](https://github.com/Lightning-AI/pytorch-lightning/blob/2.6.6/src/lightning/pytorch/trainer/trainer.py),
[checkpoint connector](https://github.com/Lightning-AI/pytorch-lightning/blob/2.6.6/src/lightning/pytorch/trainer/connectors/checkpoint_connector.py).

````

<a id="resource-bbef46420e1ecc2d"></a>

### `references/distributed_training.md`

<!-- embedded-resource: {"path":"references/distributed_training.md","encoding":"utf-8","bytes":7548,"sha256":"0a8b2b4a9975b170750db85c334288bd48b46fd06eb5c00589b17a187d9e4591"} -->
````markdown
# Distributed training contracts

Reviewed against the Lightning 2.6.6 release source. A two-process CPU DDP check validates synchronized means and demonstrates
evaluation sampler padding. It does not validate CUDA collectives, FSDP,
DeepSpeed, TPU or multi-node launching. All multi-device commands below are illustrative and require the
specified hardware, process launcher and compatible dependencies.

## Choose using measured memory

DDP keeps a full model, gradients and optimizer replica on each device. Use it
when each replica plus peak activations fits, and scale after a one-device smoke
run. FSDP shards training state and adds communication; DeepSpeed offers ZeRO
stages and offloading. There is no universal 500M/10B parameter cutoff or
universal fastest strategy: precision, optimizer, sequence length, activations,
batch size and interconnect determine memory and throughput.

```python
from datetime import timedelta
from lightning.pytorch.strategies import DDPStrategy
trainer = L.Trainer(
    accelerator="gpu", devices=4,
    strategy=DDPStrategy(find_unused_parameters=False,
                         gradient_as_bucket_view=True,
                         timeout=timedelta(minutes=30)),
    precision="16-mixed", accumulate_grad_batches=4,
)
```

Use `find_unused_parameters=False` only when all relevant parameters participate
in every backward pass; true adds graph traversal but supports unused parameters.
Set the process-group timeout with `DDPStrategy(timeout=...)`; `NCCL_TIMEOUT`
is not a supported replacement. NCCL is the usual CUDA backend, gloo for CPU.
`ddp_spawn` requires picklable objects and an import-safe main guard and is not a
generic fix for a distributed configuration bug. Prefer a script for scaling.

Effective batch size is local batch times world size times accumulation for
full accumulation windows. A partial final window, token masks and uneven ranks
need separate accounting. Treat linear learning-rate scaling as a hypothesis to
validate, not an automatic rule.

## Sampling, metrics and writes

Lightning replaces ordinary map-style loader samplers by DistributedSampler
when needed. To own sampling, use `use_distributed_sampler=False` and implement
correct rank/worker sharding and epoch reseeding. IterableDataset is not
sharded automatically. DistributedSampler can pad repeated indices when the
sample count is not divisible by world size, including validation/test. For
published metrics use a separate `Trainer(accelerator="cpu", devices=1)` or a
validated nonduplicating distributed evaluator.

`self.log(..., sync_dist=True, batch_size=...)` reduces tensor means across
ranks; all ranks must call it consistently. Use TorchMetrics objects for
nonlinear metrics. Rank-zero-only logging is unsuitable for monitored metrics
that all ranks need. Collect predictions using rank-specific outputs and stable
sample IDs; rank zero alone sees only its shard. `trainer.save_checkpoint` must
be called by every rank because sharded strategies use collectives. Use
rank-zero guards for ordinary shared-file writes that need no collectives.

## FSDP

```python
from lightning.pytorch.strategies import FSDPStrategy
import torch.nn as nn
trainer = L.Trainer(
    accelerator="gpu", devices=4, precision="bf16-mixed",
    strategy=FSDPStrategy(
        auto_wrap_policy={nn.TransformerEncoderLayer},
        activation_checkpointing_policy={nn.TransformerEncoderLayer},
        sharding_strategy="FULL_SHARD", cpu_offload=False,
        state_dict_type="sharded",
    ),
)
```

The policy classes must actually occur in the model. `mixed_precision` on
FSDPStrategy expects a PyTorch `MixedPrecision` object, not `True`; normally let
Trainer precision configure it. `FULL_SHARD` reshards parameters after forward
and backward; `SHARD_GRAD_OP` keeps parameters unsharded between forward and
backward but reshards after backward. It is not merely gradient/optimizer-only
sharding with permanently replicated parameters. `HYBRID_SHARD` shards within
node groups and replicates across them. CPU offloading trades memory for
transfer overhead and has gradient-accumulation constraints; validate the chosen
combination.

Use idempotent `configure_model()` for large model construction in the strategy
context. Do not allocate a giant model unconditionally in `__init__` or use the
deprecated `configure_sharded_model` hook. A sharded checkpoint is a directory;
keep its files together and resume via Trainer with the matching strategy.
`load_from_checkpoint` does not support sharded checkpoints. Full state dicts
are more portable but may require substantial rank-zero CPU memory.

## DeepSpeed

Lightning 2.6.6's DeepSpeedStrategy explicitly requires CUDA, even though
DeepSpeed upstream has other accelerator work. Install PyTorch first and use a
compatible DeepSpeed build; `ds_report` reports available ops. Pip installation
does not inherently compile every CUDA op: many compile just in time and need
their own compiler/toolkit dependencies.

```python
from lightning.pytorch.strategies import DeepSpeedStrategy
trainer = L.Trainer(
    accelerator="gpu", devices=4, precision="16-mixed",
    strategy=DeepSpeedStrategy(stage=3, offload_optimizer=True,
                              offload_parameters=True),
    accumulate_grad_batches=4,
)
```

Stage 1 shards optimizer state, stage 2 also gradients, stage 3 also parameters.
Aliases include `deepspeed_stage_1`, `_2`, `_3`, `_2_offload`, `_3_offload`, and
`deepspeed_stage_3_offload_nvme`. CPU and NVMe offload are distinct settings;
ensure memory/storage bandwidth and explicit writable paths.

Prefer the strategy's typed arguments for a small configuration. If supplying a
DeepSpeed JSON/dict, use actual numeric sizes: Hugging Face's `"auto"` bucket and
batch settings are not a general Lightning/DeepSpeed JSON contract. Verify
optimizer ownership, Trainer accumulation and precision against that config.
Keep the full sharded checkpoint directory for resume; a consolidated FP32
weights file is for model loading, not complete optimizer recovery.

## Multi-node launch

Setting `num_nodes` does not allocate hosts or open rendezvous ports. Every node
needs the same code/dependencies and accessible data/checkpoints. For a SLURM
setup that launches one process per GPU:

```bash
#SBATCH --nodes=2
#SBATCH --ntasks-per-node=4
#SBATCH --gpus-per-node=4
#SBATCH --time=01:00:00
srun python train.py
```

The guarded script constructs `Trainer(accelerator="gpu", devices=4,
num_nodes=2, strategy="ddp")`. On a manually managed cluster, configure the
actual LightningEnvironment variables consistently (MASTER_ADDR, MASTER_PORT,
NODE_RANK) and launch the script on every node, or use a supported `torchrun`
launch with the correct node ranks. Merely parsing `--node_rank` without passing
it to the launcher/environment has no effect.

Sources: [DDP strategy](https://github.com/Lightning-AI/pytorch-lightning/blob/2.6.6/src/lightning/pytorch/strategies/ddp.py),
[FSDP strategy](https://github.com/Lightning-AI/pytorch-lightning/blob/2.6.6/src/lightning/pytorch/strategies/fsdp.py),
[FSDP guide](https://github.com/Lightning-AI/pytorch-lightning/blob/2.6.6/docs/source-pytorch/advanced/model_parallel/fsdp.rst),
[DeepSpeed strategy](https://github.com/Lightning-AI/pytorch-lightning/blob/2.6.6/src/lightning/pytorch/strategies/deepspeed.py),
[DeepSpeed install](https://www.deepspeed.ai/tutorials/advanced-install/),
[cluster guide](https://github.com/Lightning-AI/pytorch-lightning/blob/2.6.6/docs/source-pytorch/clouds/cluster_advanced.rst).

````

<a id="resource-72407f46f89c926f"></a>

### `references/lightning_module.md`

<!-- embedded-resource: {"path":"references/lightning_module.md","encoding":"utf-8","bytes":5700,"sha256":"0e33e3f04f8c9e25a8c03b51ec8e3d9ad3b968b5789eb36341e2f3198535d35b"} -->
````markdown
# LightningModule contracts

Reviewed against Lightning 2.6.6. The executable example is
[`template_lightning_module.py`](../scripts/template_lightning_module.py).
Fragments with project-defined names below are illustrative.

## Model and hooks

Implement `__init__`, `forward`, `training_step`, and `configure_optimizers`.
Validation, test, and prediction are separate hooks; `fit()` does not run `test()`.
Automatic optimization expects a differentiable scalar loss or a dictionary with
`loss`. Returning `None` intentionally skips that training batch; it is not a
substitute for returning the loss when training is intended.

`validation_step` and `test_step` run in evaluation mode with gradients disabled;
`predict_step` also runs through the evaluation machinery. For derivative-based
scientific inference, use `Trainer(inference_mode=False)` and explicitly enable
gradients in the appropriate step. After evaluation, Lightning restores the
previous training mode. Do not keep stochastic training augmentation in an
evaluation DataLoader merely because dropout is disabled.

Use `on_train_epoch_end` / `on_validation_epoch_end` for epoch work. The old
`training_epoch_end(outputs)` / `validation_epoch_end(outputs)` hooks are removed.
If you keep outputs yourself, detach them and clear them after reduction. A
TorchMetrics state usually uses less memory than retaining every prediction.
`setup(stage)` runs for fit/validate/test/predict; `configure_model()` can create
large layers in a strategy-aware context and must be idempotent. The old
`configure_sharded_model()` hook is deprecated.

## Optimizers

Automatic optimization supports one optimizer. For a monitored scheduler:

```python
def configure_optimizers(self):
    optimizer = torch.optim.Adam(self.parameters(), lr=self.hparams.learning_rate)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode="min")
    return {
        "optimizer": optimizer,
        "lr_scheduler": {
            "scheduler": scheduler,
            "monitor": "val/loss",
            "interval": "epoch",
            "frequency": 1,
            "strict": True,
        },
    }
```

Log that exact key on every scheduled validation pass. Align scheduler frequency
with `check_val_every_n_epoch`; the bundled template assumes validation every
epoch. `ReduceLROnPlateau` no longer accepts `verbose`. For a per-step scheduler,
set `interval="step"`; `trainer.estimated_stepping_batches` includes accumulation
and is useful for `OneCycleLR(total_steps=...)`.

Multiple optimizers require `self.automatic_optimization = False`. An illustrative
manual step for one of them is:

```python
opt_g, opt_d = self.optimizers()
self.toggle_optimizer(opt_g)
opt_g.zero_grad()
g_loss = self.generator_loss(batch)
self.manual_backward(g_loss)
self.clip_gradients(opt_g, gradient_clip_val=1.0, gradient_clip_algorithm="norm")
opt_g.step()
self.untoggle_optimizer(opt_g)
# Compute a fresh discriminator loss and repeat with opt_d.
```

Manual optimization owns zeroing, backward, stepping, accumulation, clipping,
and scheduler steps. Trainer automatic-optimization settings do not implement
those operations for you. Use Lightning's optimizer wrappers and
`manual_backward` to preserve precision/strategy integration.

## Metrics and gradients

For a per-example mean, specify its batch size:

```python
self.log("val/loss", loss, on_step=False, on_epoch=True,
         batch_size=y.size(0), sync_dist=True)
```

Lightning weights batch means by sample count. `sync_dist` defaults to false;
all ranks must call a synchronized log in the same order. A global AUROC/F1 is
not the average of batch or rank AUROC/F1 values: use independent train/val/test
TorchMetrics instances and log the metric object. See [logging](logging.md).

`on_after_backward` sees scaled FP16 gradients before unscaling. Inspect unscaled
gradients in `on_before_optimizer_step(self, optimizer)`, after accumulation.
For logging, compute norms without mutating gradients; use Trainer clipping in
automatic optimization. Calling `clip_grad_norm_` just to inspect norms can
silently change training, especially before unscaling.

## Checkpoint and inference

Call `save_hyperparameters()` in `__init__`; exclude modules, data, credentials,
and other unsuitable constructor arguments with `ignore=[...]`. Supply excluded
arguments explicitly when loading. `current_epoch` is zero based;
`global_step` counts optimizer steps, not batches.

```python
model = TemplateLightningModule.load_from_checkpoint(
    "checkpoints/last.ckpt", map_location="cpu", weights_only=True,
)
model.eval()
with torch.inference_mode():
    predictions = model(data)
```

This restores the module's parameters and constructor hyperparameters. To resume
optimizer/scheduler/loop/callback state, use a new Trainer with
`fit(model, datamodule=dm, ckpt_path=path, weights_only=True)` instead. Do not
confuse `weights_only=True` (restricted deserialization) with
`ModelCheckpoint(save_weights_only=True)` (omits training state).

Lightning 2.6.6 patches checkpoint class/instantiator validation vulnerabilities.
Still load only provenance-checked checkpoints. Never switch to
`weights_only=False` merely to bypass an error from an unknown checkpoint.
Custom checkpoint values should be tensors and simple serializable values when
using restricted loading.

Sources: [2.6.6 module API/source](https://github.com/Lightning-AI/pytorch-lightning/blob/2.6.6/src/lightning/pytorch/core/module.py),
[optimization guide](https://github.com/Lightning-AI/pytorch-lightning/blob/2.6.6/docs/source-pytorch/common/optimization.rst),
[checkpoint fixes](https://github.com/Lightning-AI/pytorch-lightning/releases/tag/2.6.6).

````

<a id="resource-fe7b46caff2f1f1e"></a>

### `references/logging.md`

<!-- embedded-resource: {"path":"references/logging.md","encoding":"utf-8","bytes":7934,"sha256":"624f90f1d0aaf7143de4ba90b855cb541065dbec1d8ac2ca3fb766a91e2d07d4"} -->
````markdown
# Metrics and logger integrations

Reviewed for Lightning 2.6.6. CSV logging is exercised locally; external logger
integrations below are documentation/source-verified illustrations, not tested
hosted-service sessions. No tracking server is required for the bundled scripts.

## Local first

```python
from lightning.pytorch.loggers import CSVLogger
logger = CSVLogger("logs", name="experiment", version="run-001")
trainer = L.Trainer(logger=logger, log_every_n_steps=1)
```

CSVLogger writes `metrics.csv` and, when hyperparameters are logged,
`hparams.yaml`. `logger=True` selects TensorBoard only when `tensorboard` or
`tensorboardX` is installed; otherwise it selects CSV. `logger=False` disables
backend logging, while metrics can still be available for callbacks.

TensorBoard needs the optional `tensorboard` package:

```python
from lightning.pytorch.loggers import TensorBoardLogger
logger = TensorBoardLogger("logs", name="experiment", default_hp_metric=False)
# View with: tensorboard --logdir logs
```

Its `.experiment` is a SummaryWriter with methods such as `add_image`,
`add_histogram`, `add_graph`, `add_figure`, `add_text`, and `add_audio`. These are
TensorBoard-specific, not common methods on every logger. Run direct experiment
calls only on global rank zero, check the logger type, detach tensors and close
figures. Gate expensive media logging and avoid exposing private samples.

## Metric semantics

For a batch mean loss/accuracy, use an explicit sample count:

```python
self.log("val/loss", loss, on_step=False, on_epoch=True,
         batch_size=y.size(0), sync_dist=True, prog_bar=True)
```

Epoch tensor means are weighted by `batch_size`. With masks/tokens, decide
whether the target is a mean per example or per valid token; use its actual
normalizing count rather than blindly taking the tensor's first dimension.
`sync_dist=False` is the default. All ranks must participate in synchronized
calls; rank-dependent conditionals can hang. `rank_zero_only=True` tells
Lightning that the caller logs only on rank zero; it is not a decorator that
prevents other ranks executing code, and such a metric must not drive a
synchronized callback monitor.

`on_step`/`on_epoch` defaults depend on the hook: training_step defaults to
step-only, validation/test steps to epoch-only. Not every hook permits logging.
Set flags explicitly when the reduction matters. Both true creates `_step` and
`_epoch` names; monitor the correct one. `reduce_fx` supports mean/sum/min/max;
it does not make a nonlinear batch metric globally correct.

For AUROC, F1, precision/recall and other nonlinear metrics, maintain a
TorchMetrics instance per stage/loader and log the **object**:

```python
# in __init__
from torchmetrics.classification import MulticlassAccuracy
self.val_accuracy = MulticlassAccuracy(num_classes=10, average="micro")

# in validation_step
self.val_accuracy.update(logits, y)
self.log("val/accuracy", self.val_accuracy, on_step=False, on_epoch=True)
```

TorchMetrics manages distributed state synchronization and Lightning resets
logged metric objects between epochs. Logging a scalar returned from a metric
call instead loses that lifecycle contract. Do not share one instance between
train and validation. For scientific test metrics, DDP sampler padding still
biases sample coverage even if the metric reduction is correct.

## Optional tracking services

Install only the selected backend. Use provider credentials through its existing
configuration/environment, not embedded in code or saved hyperparameters.
SDKs choose network endpoints/authentication and handle their request bodies;
Lightning logger wrappers do not define independent REST endpoints or pagination.
Confirm the actual target account/project/server before enabling online logging.

| Logger | Current contract and data destination |
| --- | --- |
| `WandbLogger` | Requires `wandb`; `offline=False`, `log_model=False` by default. Online runs send metrics/hyperparameters to the configured W&B backend. `log_model=True` logs checkpoints at finalization (and during training when saving all); `"all"` logs each saved checkpoint. |
| `MLFlowLogger` | Requires `mlflow` (the slim client can suffice for remote tracking). Explicit `tracking_uri` overrides `MLFLOW_TRACKING_URI`; without a URI the wrapper falls back to `file:./mlruns`. `log_model=False` is default. The current MLflow SDK's default backend alone does not change that wrapper fallback. |
| `CometLogger` | Requires `comet-ml`; current Lightning arguments are `project`, `online`, and `name` via kwargs. Old `project_name`, `offline`, `experiment_name`, and `save_dir` are deprecated by the wrapper. The constructor can create an experiment immediately. |

Offline W&B illustration (no model artifacts):

```python
from lightning.pytorch.loggers import WandbLogger
logger = WandbLogger(project="my-project", save_dir="logs",
                     offline=True, log_model=False)
```

Do not reuse an already active online W&B run when expecting offline isolation.
Lightning rejects `offline=True` combined with model uploading. Offline files
may later be uploaded only when that is intended. Avoid automatic `.watch` or
media/artifact uploads without a concrete experiment need.

MLflow server illustration (requires a configured server and authorization):

```python
from lightning.pytorch.loggers import MLFlowLogger
logger = MLFlowLogger(experiment_name="my-experiment", run_name="run-001",
                      tracking_uri="http://127.0.0.1:5000", log_model=False)
logger.log_metrics({"val_loss": 0.5}, step=1)
```

The example URI is a local server the user must run, not a public service.
`logger.experiment` is an `MlflowClient`; direct `log_metric` needs
`run_id=logger.run_id, key=..., value=...`. Prefer the wrapper's `log_metrics`
for rank handling and consistent step semantics.

For Comet, verify the installed wrapper/SDK pair before relying on offline
persistence: Lightning 2.6.6 sets `ExperimentConfig(disabled=True)` when
`online=False`, although the Comet SDK's `start(online=False)` normally creates
an offline experiment. The SDK now favors `project_name`, while Lightning's
wrapper still favors `project` and forwards it. Use CSV for a guaranteed local
smoke run; do not treat an untested Comet constructor as a no-side-effect probe.
Online Comet needs configured authentication (e.g. `COMET_API_KEY`) and explicit
user intent to send the logged data.

Neptune's service permanently shut down March 5, 2026, and Lightning removed
NeptuneLogger in 2.6.4. Do not suggest restoring it by pinning an old client.

For multiple backends, pass `logger=[...]`; direct media calls must iterate
`self.loggers` and dispatch by type. A custom Logger must implement `name`,
`version`, `log_metrics`, and `log_hyperparams`; if overriding `save_dir`, use a
property backed by `_save_dir` (the base property has no setter). Decorate backend
writes with `rank_zero_only`. Implement `save`/`finalize` when flushing is needed.

Sources: [tensor aggregation](https://github.com/Lightning-AI/pytorch-lightning/blob/2.6.6/src/lightning/pytorch/trainer/connectors/logger_connector/result.py),
[W&B wrapper](https://github.com/Lightning-AI/pytorch-lightning/blob/2.6.6/src/lightning/pytorch/loggers/wandb.py),
[W&B 0.30 initialization](https://github.com/wandb/wandb/blob/v0.30.0/wandb/sdk/wandb_init.py),
[MLflow wrapper](https://github.com/Lightning-AI/pytorch-lightning/blob/2.6.6/src/lightning/pytorch/loggers/mlflow.py),
[MLflow 3.16.1 client](https://github.com/mlflow/mlflow/blob/v3.16.1/mlflow/tracking/client.py),
[Comet wrapper](https://github.com/Lightning-AI/pytorch-lightning/blob/2.6.6/src/lightning/pytorch/loggers/comet.py),
[Comet start API](https://www.comet.com/docs/v2/api-and-sdk/python-sdk/reference/start/),
[TorchMetrics integration](https://lightning.ai/docs/torchmetrics/stable/pages/lightning.html),
[Neptune shutdown](https://docs.neptune.ai/).

````

<a id="resource-cfaf6032b305828b"></a>

### `references/trainer.md`

<!-- embedded-resource: {"path":"references/trainer.md","encoding":"utf-8","bytes":5785,"sha256":"67eb14cbdd6ffd162264d5fa6c6ffecc63f55cfad75334f1bec90ed4c5b483f4"} -->
````markdown
# Trainer configuration and resume

Targets Lightning 2.6.6. See
[`quick_trainer_setup.py`](../scripts/quick_trainer_setup.py) for helpers. These
helpers log locally and monitor `val/loss`, matching the model template. GPU,
FSDP and DeepSpeed configurations remain illustrative on the CPU audit host.

## Loop entry points

`fit(model, train_dataloaders=None, val_dataloaders=None, datamodule=None,
ckpt_path=None, weights_only=None)` trains and optionally validates. Supply
loaders or a DataModule, not both. The `validate`, `test`, and `predict` methods
also accept `model`, `dataloaders`, `datamodule`, `ckpt_path`, and `weights_only`;
`predict` additionally accepts `return_predictions`.

```python
trainer.fit(model, datamodule=dm)
trainer.validate(model, datamodule=dm, ckpt_path="best", weights_only=True)
trainer.test(model, datamodule=dm, ckpt_path="best", weights_only=True)
predictions = trainer.predict(model, datamodule=dm, ckpt_path="best", weights_only=True)
```

These checkpoint aliases require a corresponding checkpoint on this Trainer.
An explicit path is clearer across sessions. Passing a model with no `ckpt_path`
evaluates the supplied weights; it does not select the best checkpoint for you.
Keep the test set independent of model selection and hyperparameter tuning.
`fit` never implicitly calls `test`.

## Parameters that commonly cause mistakes

| Parameter | Contract |
| --- | --- |
| `max_epochs` | Constructor default is `None`; resolves to 1000 only if neither an epoch, step nor time limit is set. Prefer an explicit limit. |
| `max_steps` | Optimizer-step limit, default -1. Stops at the first reached limit together with `max_epochs`. |
| `max_time` | `DD:HH:MM:SS`, `timedelta`, or a timedelta-compatible dict. It requests a stop; it cannot protect against immediate scheduler kill. |
| `accelerator`, `devices` | Use `"cpu", 1` for a smoke test. CPU `devices=4` means four processes, not a four-thread limit. `"gpu"` selects an available GPU backend; CUDA-specific strategies need CUDA. |
| `precision` | `"32-true"` is default. `"16-mixed"` and `"bf16-mixed"` require appropriate hardware/strategy support. |
| `accumulate_grad_batches` | Integer. For changing accumulation use `GradientAccumulationScheduler(scheduling={0: 4, 5: 2})`; do not pass a dict here. |
| `check_val_every_n_epoch` | Defaults to 1; affects checkpoint/early-stop and plateau-scheduler cadence. |
| `val_check_interval` | Float fraction of epoch, integer training-batch count, or a time string/timedelta/dict in 2.6.6. Integer across-epoch checks use `check_val_every_n_epoch=None`. |
| `limit_*_batches` | Integer means a count; float means a fraction, applied per loader. `1` and `1.0` differ. |
| `num_sanity_val_steps` | Default 2; runs validation before training. Exclude sanity checks from custom evaluation artifacts. |
| `logger` | Default enabled: TensorBoard if installed, CSV otherwise. Explicit `logger=False` disables backend logging. |
| `log_every_n_steps` | Default 50. A short run needs a smaller value for step logs. |
| `enable_checkpointing` | Default true. `False` conflicts with a supplied ModelCheckpoint callback. |
| `gradient_clip_val` | Applies to automatic optimization, after precision unscaling. Manual optimization must clip explicitly. |
| `inference_mode` | Default true for validate/test/predict. Use false plus `torch.enable_grad()` for derivative calculations. |
| `benchmark` | Default None preserves current cuDNN state unless deterministic mode makes it false. |

IPU/HPU and other plugin accelerators require their supported external integration;
do not assume an accelerator name in an old example is installed by core
Lightning. Check `Trainer` against the selected release and hardware.

## Meaningful smoke and resume

`fast_dev_run=True` runs one batch in the invoked loops and suppresses logging,
checkpointing and early stopping. It tests basic hook plumbing, not real
checkpoint behavior. Use a short normal CPU fit to test those features:

```python
trainer = L.Trainer(
    accelerator="cpu", devices=1, max_epochs=1,
    limit_train_batches=2, limit_val_batches=2,
    logger=False, enable_progress_bar=False,
    callbacks=[L.pytorch.callbacks.ModelCheckpoint(
        dirpath="checkpoints", monitor="val/loss", save_last=True,
    )],
)
trainer.fit(model, datamodule=dm)
path = trainer.checkpoint_callback.last_model_path
resumed = L.Trainer(accelerator="cpu", devices=1, max_epochs=2, logger=False)
resumed.fit(new_model, datamodule=new_dm, ckpt_path=path, weights_only=True)
```

`max_epochs=2` is the total target, not two additional epochs. A full checkpoint
restores model, optimizer, scheduler, loop, callback and DataModule state.
Recreate the same callback configuration; changing checkpoint directories may
prevent restoration of ranked-file bookkeeping. A weights-only saved checkpoint
cannot resume the optimizer/loop. `load_from_checkpoint` alone is model loading,
not a training resume. Exact continuation additionally depends on RNG, workers,
sampler/stream state, data order, hardware and software versions.

Call `L.seed_everything(seed, workers=True)` **before** constructing model/data.
Use `deterministic=True, benchmark=False` where supported, and record versions,
seeds, split IDs and device count. This does not promise identical results across
PyTorch releases, devices or distributed layouts.

Sources: [Trainer signature and semantics](https://github.com/Lightning-AI/pytorch-lightning/blob/2.6.6/src/lightning/pytorch/trainer/trainer.py),
[default logger selection](https://github.com/Lightning-AI/pytorch-lightning/blob/2.6.6/src/lightning/pytorch/trainer/connectors/logger_connector/logger_connector.py),
[PyTorch reproducibility](https://docs.pytorch.org/docs/2.14/notes/randomness.html).

````

<a id="resource-466df9e4d6f554cd"></a>

### `scripts/quick_trainer_setup.py`

<!-- embedded-resource: {"path":"scripts/quick_trainer_setup.py","encoding":"utf-8","bytes":14481,"sha256":"1b700c1dde892042252cee202fa8bcfd26b035e73eb4617362bfaa6f891126e1"} -->
````python
"""
Quick Trainer Setup Examples for PyTorch Lightning.

Targets Lightning 2.6.6. Helpers use local loggers and monitor val/loss, matching
template_lightning_module.py. GPU/FSDP/DeepSpeed configurations are illustrative;
CPU tests exercise the single-device helper with explicit CPU/full-precision overrides.
This script provides Trainer configurations for common use cases.
Copy and modify these configurations for your specific needs.
"""

import lightning as L
from lightning.pytorch.callbacks import (
    ModelCheckpoint,
    EarlyStopping,
    LearningRateMonitor,
)
from lightning.pytorch import loggers as pl_loggers
from lightning.pytorch.strategies import DDPStrategy, FSDPStrategy


# =============================================================================
# 1. BASIC TRAINING (Single GPU/CPU)
# =============================================================================

def basic_trainer():
    """
    Simple trainer for quick prototyping.
    Use for: Small models, debugging, single GPU training
    """
    trainer = L.Trainer(
        max_epochs=10,
        accelerator="auto",  # Automatically select GPU/CPU
        devices=1,           # Keep the basic smoke run on one device
        enable_progress_bar=True,
        logger=pl_loggers.CSVLogger("logs", name="basic"),
    )
    return trainer


# =============================================================================
# 2. DEBUGGING CONFIGURATION
# =============================================================================

def debug_trainer():
    """
    Trainer for debugging with fast dev run and anomaly detection.
    Use for: Finding bugs, testing code quickly
    """
    trainer = L.Trainer(
        fast_dev_run=True,           # Run 1 batch through train/val/test
        accelerator="cpu",            # Use CPU for easier debugging
        detect_anomaly=True,          # Detect NaN/Inf in gradients
        log_every_n_steps=1,         # Log every step
        enable_progress_bar=True,
    )
    return trainer


# =============================================================================
# 3. PRODUCTION TRAINING (Single GPU)
# =============================================================================

def production_single_gpu_trainer(
    max_epochs=100,
    log_dir="logs",
    checkpoint_dir="checkpoints",
    accelerator="gpu",
    precision="16-mixed",
):
    """
    Production-ready trainer for single GPU with checkpointing and logging.
    Use for: Final training runs on single GPU
    """
    # Callbacks
    checkpoint_callback = ModelCheckpoint(
        dirpath=checkpoint_dir,
        filename="epoch-{epoch:02d}-step-{step:06d}",
        auto_insert_metric_name=False,
        monitor="val/loss",
        mode="min",
        save_top_k=3,
        save_last=True,
        verbose=True,
    )

    early_stop_callback = EarlyStopping(
        monitor="val/loss",
        patience=10,
        mode="min",
        verbose=True,
    )

    lr_monitor = LearningRateMonitor(logging_interval="step")

    # Logger
    csv_logger = pl_loggers.CSVLogger(
        save_dir=log_dir,
        name="my_model",
    )

    # Trainer
    trainer = L.Trainer(
        max_epochs=max_epochs,
        accelerator=accelerator,
        devices=1,
        precision=precision,        # Mixed precision for speed
        callbacks=[
            checkpoint_callback,
            early_stop_callback,
            lr_monitor,
        ],
        logger=csv_logger,
        log_every_n_steps=50,
        gradient_clip_val=1.0,       # Clip gradients
        enable_progress_bar=True,
    )

    return trainer


# =============================================================================
# 4. MULTI-GPU TRAINING (DDP)
# =============================================================================

def multi_gpu_ddp_trainer(
    max_epochs=100,
    num_gpus=4,
    log_dir="logs",
    checkpoint_dir="checkpoints"
):
    """
    Multi-GPU training with Distributed Data Parallel.
    Use when a full replica plus optimizer state and activations fits per GPU
    """
    # Callbacks
    checkpoint_callback = ModelCheckpoint(
        dirpath=checkpoint_dir,
        filename="epoch-{epoch:02d}-step-{step:06d}",
        auto_insert_metric_name=False,
        monitor="val/loss",
        mode="min",
        save_top_k=3,
        save_last=True,
    )

    early_stop_callback = EarlyStopping(
        monitor="val/loss",
        patience=10,
        mode="min",
    )

    lr_monitor = LearningRateMonitor(logging_interval="step")

    # Logger
    csv_logger = pl_loggers.CSVLogger(
        name="my-project",
        save_dir=log_dir,
    )

    # Trainer
    trainer = L.Trainer(
        max_epochs=max_epochs,
        accelerator="gpu",
        devices=num_gpus,
        strategy=DDPStrategy(
            find_unused_parameters=False,
            gradient_as_bucket_view=True,
        ),
        precision="16-mixed",
        callbacks=[
            checkpoint_callback,
            early_stop_callback,
            lr_monitor,
        ],
        logger=csv_logger,
        log_every_n_steps=50,
        gradient_clip_val=1.0,
        sync_batchnorm=True,         # Sync batch norm across GPUs
    )

    return trainer


# =============================================================================
# 5. LARGE MODEL TRAINING (FSDP)
# =============================================================================

def large_model_fsdp_trainer(
    max_epochs=100,
    num_gpus=8,
    log_dir="logs",
    checkpoint_dir="checkpoints"
):
    """
    Training for memory-constrained models with FSDP.
    Use for: Large transformers, models that don't fit in single GPU
    """
    import torch.nn as nn

    # Callbacks
    checkpoint_callback = ModelCheckpoint(
        dirpath=checkpoint_dir,
        filename="epoch-{epoch:02d}-step-{step:06d}",
        auto_insert_metric_name=False,
        monitor="val/loss",
        mode="min",
        save_top_k=3,
        save_last=True,
    )

    lr_monitor = LearningRateMonitor(logging_interval="step")

    # Logger
    csv_logger = pl_loggers.CSVLogger(
        name="large-model",
        save_dir=log_dir,
    )

    # Trainer with FSDP
    trainer = L.Trainer(
        max_epochs=max_epochs,
        accelerator="gpu",
        devices=num_gpus,
        strategy=FSDPStrategy(
            sharding_strategy="FULL_SHARD",
            activation_checkpointing_policy={
                nn.TransformerEncoderLayer,
                nn.TransformerDecoderLayer,
            },
            cpu_offload=False,       # Set True if GPU memory insufficient
        ),
        precision="bf16-mixed",      # BFloat16 for A100/H100
        callbacks=[
            checkpoint_callback,
            lr_monitor,
        ],
        logger=csv_logger,
        log_every_n_steps=10,
        gradient_clip_val=1.0,
        accumulate_grad_batches=4,   # Gradient accumulation
    )

    return trainer


# =============================================================================
# 6. VERY LARGE MODEL TRAINING (DeepSpeed)
# =============================================================================

def deepspeed_trainer(
    max_epochs=100,
    num_gpus=8,
    stage=3,
    log_dir="logs",
    checkpoint_dir="checkpoints"
):
    """
    Training for very large models with DeepSpeed.
    Use when ZeRO sharding is needed; measure memory and throughput
    """
    if stage not in (1, 2, 3):
        raise ValueError("DeepSpeed stage must be 1, 2, or 3")

    # Callbacks
    checkpoint_callback = ModelCheckpoint(
        dirpath=checkpoint_dir,
        filename="{epoch:02d}-{step:06d}",
        monitor="val/loss",          # Required: save_top_k > 1 needs a quantity
        mode="min",
        save_top_k=3,
        save_last=True,
        every_n_epochs=1,           # Rank using fresh validation metrics
    )

    lr_monitor = LearningRateMonitor(logging_interval="step")

    # Logger
    csv_logger = pl_loggers.CSVLogger(
        name="very-large-model",
        save_dir=log_dir,
    )

    # Select DeepSpeed stage
    strategy = f"deepspeed_stage_{stage}"

    # Trainer
    trainer = L.Trainer(
        max_epochs=max_epochs,
        accelerator="gpu",
        devices=num_gpus,
        strategy=strategy,
        precision="16-mixed",
        callbacks=[
            checkpoint_callback,
            lr_monitor,
        ],
        logger=csv_logger,
        log_every_n_steps=10,
        gradient_clip_val=1.0,
        accumulate_grad_batches=4,
    )

    return trainer


# =============================================================================
# 7. HYPERPARAMETER TUNING
# =============================================================================

def hyperparameter_tuning_trainer(max_epochs=50):
    """
    Lightweight trainer for hyperparameter search.
    Use for: Quick experiments, hyperparameter tuning
    """
    trainer = L.Trainer(
        max_epochs=max_epochs,
        accelerator="auto",
        devices=1,
        enable_checkpointing=False,  # Don't save checkpoints
        logger=False,                 # Disable logging
        enable_progress_bar=False,
        limit_train_batches=0.5,     # Use 50% of training data
        limit_val_batches=0.5,       # Use 50% of validation data
    )
    return trainer


# =============================================================================
# 8. OVERFITTING TEST
# =============================================================================

def overfit_test_trainer(num_batches=10):
    """
    Trainer for overfitting on small subset to verify model capacity.
    Use for: Testing if model can learn, debugging
    """
    trainer = L.Trainer(
        max_epochs=100,
        accelerator="auto",
        devices=1,
        overfit_batches=num_batches,  # Overfit on N batches
        log_every_n_steps=1,
        enable_progress_bar=True,
    )
    return trainer


# =============================================================================
# 9. TIME-LIMITED TRAINING (SLURM)
# =============================================================================

def time_limited_trainer(
    max_time_hours=23.5,
    max_epochs=1000,
    checkpoint_dir="checkpoints"
):
    """
    Training with time limit for SLURM clusters.
    Use for: Cluster jobs with time limits
    """
    from datetime import timedelta

    checkpoint_callback = ModelCheckpoint(
        dirpath=checkpoint_dir,
        monitor="val/loss",          # Required: save_top_k > 1 needs a quantity
        mode="min",
        save_top_k=3,
        save_last=True,              # Important for resuming
        every_n_epochs=1,
    )

    trainer = L.Trainer(
        max_epochs=max_epochs,
        max_time=timedelta(hours=max_time_hours),
        accelerator="gpu",
        devices="auto",
        callbacks=[checkpoint_callback],
        log_every_n_steps=50,
    )

    return trainer


# =============================================================================
# 10. REPRODUCIBLE RESEARCH
# =============================================================================

def reproducible_trainer(seed=42, max_epochs=100):
    """
    Seeded trainer for repeatable runs on the same software/hardware stack.
    Use for: Publications, reproducible results
    """
    # Call this before creating the model and DataModule.
    L.seed_everything(seed, workers=True)

    # Callbacks
    checkpoint_callback = ModelCheckpoint(
        dirpath="checkpoints",
        filename="epoch-{epoch:02d}-step-{step:06d}",
        auto_insert_metric_name=False,
        monitor="val/loss",
        mode="min",
        save_top_k=3,
        save_last=True,
    )

    # Trainer
    trainer = L.Trainer(
        max_epochs=max_epochs,
        accelerator="gpu",
        devices=1,
        precision="32-true",         # Full precision for reproducibility
        deterministic=True,          # Use deterministic algorithms
        benchmark=False,             # Disable cudnn benchmarking
        callbacks=[checkpoint_callback],
        log_every_n_steps=50,
    )

    return trainer


# =============================================================================
# USAGE EXAMPLES
# =============================================================================

if __name__ == "__main__":
    from lightning.pytorch.accelerators import CUDAAccelerator

    # Trainer construction validates the requested hardware, so the GPU-only
    # configurations below can only be built where that hardware exists.
    cuda_devices = CUDAAccelerator.auto_device_count() if CUDAAccelerator.is_available() else 0

    print("PyTorch Lightning Trainer Configurations\n")

    # Example 1: Basic training
    print("1. Basic Trainer:")
    trainer = basic_trainer()
    print(f"   - Max epochs: {trainer.max_epochs}")
    print(f"   - Accelerator: {trainer.accelerator}")
    print()

    # Example 2: Debug training
    print("2. Debug Trainer:")
    trainer = debug_trainer()
    print(f"   - Fast dev run: {trainer.fast_dev_run}")
    print(f"   - Accelerator: {trainer.accelerator}")
    print()

    # Example 3: Production single GPU
    print("3. Production Single GPU Trainer:")
    if cuda_devices >= 1:
        trainer = production_single_gpu_trainer(max_epochs=100)
        print(f"   - Max epochs: {trainer.max_epochs}")
        print(f"   - Precision: {trainer.precision}")
        print(f"   - Callbacks: {len(trainer.callbacks)}")
    else:
        print("   - skipped: no CUDA GPU on this machine")
    print()

    # Example 4: Multi-GPU DDP
    print("4. Multi-GPU DDP Trainer:")
    if cuda_devices >= 4:
        trainer = multi_gpu_ddp_trainer(num_gpus=4)
        print(f"   - Strategy: {trainer.strategy}")
        print(f"   - Devices: {trainer.num_devices}")
    else:
        print(f"   - skipped: needs 4 CUDA GPUs, found {cuda_devices}")
    print()

    # Example 5: FSDP for large models
    print("5. FSDP Trainer for Large Models:")
    if cuda_devices >= 8:
        trainer = large_model_fsdp_trainer(num_gpus=8)
        print(f"   - Strategy: {trainer.strategy}")
        print(f"   - Precision: {trainer.precision}")
    else:
        print(f"   - skipped: needs 8 CUDA GPUs, found {cuda_devices}")
    print()

    print("\nTo use these configurations:")
    print("1. Import the desired function")
    print("2. Create trainer: trainer = production_single_gpu_trainer()")
    print("3. Train model: trainer.fit(model, datamodule=dm)")

````

<a id="resource-df05201465585715"></a>

### `scripts/template_datamodule.py`

<!-- embedded-resource: {"path":"scripts/template_datamodule.py","encoding":"utf-8","bytes":6882,"sha256":"3febf10bab4bf537ea584c351181d092fcdbd1fb6914fd90bb5bd4cd80134ffe"} -->
````python
"""Small, deterministic DataModule example; replace synthetic data with real splits.

The 784-feature samples match TemplateLightningModule. Random labels are only a
loop smoke test, never evidence of scientific accuracy. No files are downloaded.
"""

import lightning as L
import torch
from torch.utils.data import DataLoader, Dataset, Subset


class CustomDataset(Dataset):
    """Synthetic labelled vectors with an explicit seed and optional transform."""

    def __init__(self, data_path, transform=None, *, seed=42, num_samples=1000):
        self.data_path = data_path  # Reserved for a real dataset implementation.
        self.transform = transform
        generator = torch.Generator().manual_seed(seed)
        self.data = torch.randn(num_samples, 784, generator=generator)
        self.labels = torch.randint(0, 10, (num_samples,), generator=generator)

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        sample = self.data[idx]
        if self.transform is not None:
            sample = self.transform(sample)
        return sample, self.labels[idx]


class TemplateDataModule(L.LightningDataModule):
    """Seeded train/validation split with separate evaluation transforms.

    For real data, preserve sample IDs and preprocessing provenance in the
    checkpoint; use group/time splits where observations are correlated.
    """

    def __init__(
        self,
        data_dir: str = "./data",
        batch_size: int = 32,
        num_workers: int = 0,
        train_val_split: float = 0.8,
        pin_memory: bool = False,
        seed: int = 42,
        num_samples: int = 1000,
    ):
        super().__init__()
        if not 0 < train_val_split < 1:
            raise ValueError("train_val_split must be between 0 and 1")
        if num_samples < 2 or not 0 < int(train_val_split * num_samples) < num_samples:
            raise ValueError("Both train and validation splits must be nonempty")
        if batch_size < 1 or num_workers < 0:
            raise ValueError("batch_size must be positive and num_workers nonnegative")
        self.save_hyperparameters()
        self.train_dataset = self.val_dataset = None
        self.test_dataset = self.predict_dataset = None

    def prepare_data(self):
        """Download/cache here, if needed; do not assign distributed state.

        Lightning calls this on local rank zero on each node by default. Set
        prepare_data_per_node=False for one global writer with shared storage.
        This synthetic example has no preparation or network access.
        """

    def _dataset(self, transform, seed_offset=0):
        return CustomDataset(
            self.hparams.data_dir,
            transform=transform,
            seed=self.hparams.seed + seed_offset,
            num_samples=self.hparams.num_samples,
        )

    def setup(self, stage=None):
        """Build per-process state, including standalone validate()."""
        if stage not in (None, "fit", "validate", "test", "predict"):
            raise ValueError(f"Unsupported stage: {stage}")
        if stage in (None, "fit", "validate"):
            indices = torch.randperm(
                self.hparams.num_samples,
                generator=torch.Generator().manual_seed(self.hparams.seed),
            ).tolist()
            boundary = int(self.hparams.train_val_split * len(indices))
            # Two dataset views have identical underlying samples but different
            # transforms; mutating one Subset's dataset must not augment validation.
            self.train_dataset = Subset(
                self._dataset(self._get_train_transforms()), indices[:boundary]
            )
            self.val_dataset = Subset(
                self._dataset(self._get_test_transforms()), indices[boundary:]
            )
        if stage in (None, "test"):
            self.test_dataset = self._dataset(self._get_test_transforms(), seed_offset=1)
        if stage in (None, "predict"):
            self.predict_dataset = self._dataset(self._get_test_transforms(), seed_offset=2)

    def _get_train_transforms(self):
        """Override with training-only augmentation, fit on training data only."""
        return None

    def _get_test_transforms(self):
        """Override with deterministic transforms using training-fitted parameters."""
        return None

    def _loader(self, dataset, *, training=False):
        if dataset is None:
            raise RuntimeError("Call setup() for this stage before requesting a DataLoader")
        return DataLoader(
            dataset,
            batch_size=self.hparams.batch_size,
            shuffle=training,
            num_workers=self.hparams.num_workers,
            pin_memory=self.hparams.pin_memory,
            persistent_workers=self.hparams.num_workers > 0,
            drop_last=False,
        )

    def train_dataloader(self):
        return self._loader(self.train_dataset, training=True)

    def val_dataloader(self):
        return self._loader(self.val_dataset)

    def test_dataloader(self):
        return self._loader(self.test_dataset)

    def predict_dataloader(self):
        return self._loader(self.predict_dataset)

    def state_dict(self):
        """Enough provenance to regenerate this synthetic dataset and its split."""
        return {
            key: self.hparams[key]
            for key in ("train_val_split", "seed", "num_samples")
        }

    def load_state_dict(self, state_dict):
        """Lightning restores DataModule state after setup; rebuild existing views."""
        stages = []
        if self.train_dataset is not None or self.val_dataset is not None:
            stages.append("fit")
        if self.test_dataset is not None:
            stages.append("test")
        if self.predict_dataset is not None:
            stages.append("predict")
        for key in ("train_val_split", "seed", "num_samples"):
            if key in state_dict:  # Accept older checkpoints containing just ratio.
                self.hparams[key] = state_dict[key]
        if not 0 < int(self.hparams.train_val_split * self.hparams.num_samples) < self.hparams.num_samples:
            raise ValueError("Restored split must have nonempty train and validation sets")
        for stage in stages:
            self.setup(stage)

    def teardown(self, stage=None):
        if stage in (None, "fit", "validate"):
            self.train_dataset = self.val_dataset = None
        if stage in (None, "test"):
            self.test_dataset = None
        if stage in (None, "predict"):
            self.predict_dataset = None


if __name__ == "__main__":
    dm = TemplateDataModule(batch_size=64)
    dm.prepare_data()
    dm.setup("fit")
    print(f"[OK] Train/validation samples: {len(dm.train_dataset)}/{len(dm.val_dataset)}")
    print(f"[OK] Batch shape: {tuple(next(iter(dm.train_dataloader()))[0].shape)}")

````

<a id="resource-6ef45ba853b354b8"></a>

### `scripts/template_lightning_module.py`

<!-- embedded-resource: {"path":"scripts/template_lightning_module.py","encoding":"utf-8","bytes":6237,"sha256":"2053136d3bc5523661dbbfce64c4b4506415e679cc34edc60ba9242c8d3dfb71"} -->
````python
"""
Template for creating a PyTorch Lightning Module.

This template provides a complete boilerplate for building a LightningModule
with all essential methods and best practices.
"""

import lightning as L
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.optim import Adam
from torch.optim.lr_scheduler import ReduceLROnPlateau


class TemplateLightningModule(L.LightningModule):
    """
    Template LightningModule for building deep learning models.

    Args:
        learning_rate: Learning rate for optimizer
        hidden_dim: Hidden dimension size
        dropout: Dropout probability
    """

    def __init__(
        self,
        learning_rate: float = 0.001,
        hidden_dim: int = 256,
        dropout: float = 0.1,
    ):
        super().__init__()

        # Save hyperparameters (accessible via self.hparams)
        self.save_hyperparameters()

        # Define your model architecture
        self.model = nn.Sequential(
            nn.Linear(784, self.hparams.hidden_dim),
            nn.ReLU(),
            nn.Dropout(self.hparams.dropout),
            nn.Linear(self.hparams.hidden_dim, 10),
        )

        # Optional: Define metrics
        # from torchmetrics import Accuracy
        # self.train_accuracy = Accuracy(task="multiclass", num_classes=10)
        # self.val_accuracy = Accuracy(task="multiclass", num_classes=10)

    def forward(self, x):
        """
        Forward pass of the model.

        Args:
            x: Input tensor

        Returns:
            Model output
        """
        return self.model(x)

    def training_step(self, batch, batch_idx):
        """
        Training step (called for each training batch).

        Args:
            batch: Current batch of data
            batch_idx: Index of the current batch

        Returns:
            Loss tensor
        """
        x, y = batch

        # Forward pass
        logits = self(x)
        loss = F.cross_entropy(logits, y)

        # Calculate accuracy (optional)
        preds = torch.argmax(logits, dim=1)
        acc = (preds == y).float().mean()

        # Log metrics
        self.log("train/loss", loss, on_step=True, on_epoch=True, prog_bar=True, batch_size=y.size(0), sync_dist=True)
        self.log("train/acc", acc, on_step=True, on_epoch=True, batch_size=y.size(0), sync_dist=True)
        self.log("learning_rate", self.optimizers().param_groups[0]["lr"])

        return loss

    def validation_step(self, batch, batch_idx):
        """
        Validation step (called for each validation batch).

        Args:
            batch: Current batch of data
            batch_idx: Index of the current batch
        """
        x, y = batch

        # Forward pass
        logits = self(x)
        loss = F.cross_entropy(logits, y)

        # Calculate accuracy
        preds = torch.argmax(logits, dim=1)
        acc = (preds == y).float().mean()

        # Log metrics (automatically aggregated across batches)
        self.log("val/loss", loss, on_epoch=True, prog_bar=True, batch_size=y.size(0), sync_dist=True)
        self.log("val/acc", acc, on_epoch=True, prog_bar=True, batch_size=y.size(0), sync_dist=True)

    def test_step(self, batch, batch_idx):
        """
        Test step (called for each test batch).

        Args:
            batch: Current batch of data
            batch_idx: Index of the current batch
        """
        x, y = batch

        # Forward pass
        logits = self(x)
        loss = F.cross_entropy(logits, y)

        # Calculate accuracy
        preds = torch.argmax(logits, dim=1)
        acc = (preds == y).float().mean()

        # Log metrics
        self.log("test/loss", loss, on_epoch=True, batch_size=y.size(0), sync_dist=True)
        self.log("test/acc", acc, on_epoch=True, batch_size=y.size(0), sync_dist=True)

    def predict_step(self, batch, batch_idx, dataloader_idx=0):
        """
        Prediction step (called for each prediction batch).

        Args:
            batch: Current batch of data
            batch_idx: Index of the current batch
            dataloader_idx: Index of the dataloader (if multiple)

        Returns:
            Predictions
        """
        x, y = batch
        logits = self(x)
        preds = torch.argmax(logits, dim=1)
        return preds

    def configure_optimizers(self):
        """
        Configure optimizers and learning rate schedulers.

        Returns:
            Optimizer and scheduler configuration
        """
        # Define optimizer
        optimizer = Adam(
            self.parameters(),
            lr=self.hparams.learning_rate,
            weight_decay=1e-5,
        )

        # Define scheduler. PyTorch removed the schedulers' `verbose` argument;
        # use LearningRateMonitor or the logged learning_rate metric instead.
        scheduler = ReduceLROnPlateau(
            optimizer,
            mode="min",
            factor=0.5,
            patience=5,
        )

        # Return configuration
        return {
            "optimizer": optimizer,
            "lr_scheduler": {
                "scheduler": scheduler,
                "monitor": "val/loss",
                "interval": "epoch",
                "frequency": 1,
            },
        }

    # Optional: Add custom methods for model-specific logic

    def on_train_epoch_end(self):
        """Called at the end of each training epoch."""
        # Example: Log custom metrics
        pass

    def on_validation_epoch_end(self):
        """Called at the end of each validation epoch."""
        # Example: Compute epoch-level metrics
        pass


# Example usage
if __name__ == "__main__":
    # Create model
    model = TemplateLightningModule(
        learning_rate=0.001,
        hidden_dim=256,
        dropout=0.1,
    )

    # Create trainer
    trainer = L.Trainer(
        max_epochs=10,
        accelerator="auto",
        devices=1,
        logger=False,
    )

    # Train (you need to provide train_dataloader and val_dataloader)
    # trainer.fit(model, train_dataloader, val_dataloader)

    n_parameters = sum(p.numel() for p in model.parameters())
    print(f"Model created with {n_parameters:,} parameters")
    print(f"Hyperparameters: {model.hparams}")

````
