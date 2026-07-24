from PyQt6.QtCore import QObject, pyqtSignal, QRunnable, QThreadPool
import traceback
import sys
from collections import OrderedDict

class WorkerSignals(QObject):
    finished = pyqtSignal()
    error = pyqtSignal(tuple)
    result = pyqtSignal(object)
    progress = pyqtSignal(int)
    status = pyqtSignal(str)

class Worker(QRunnable):
    def __init__(self, fn, *args, **kwargs):
        super(Worker, self).__init__()
        self.fn = fn
        self.args = args
        self.kwargs = kwargs
        self.signals = WorkerSignals()
        self.task_id = id(self)

    def run(self):
        try:
            result = self.fn(
                progress_callback=self.signals.progress.emit,
                status_callback=self.signals.status.emit,
                *self.args, **self.kwargs
            )
        except:
            traceback.print_exc()
            exctype, value = sys.exc_info()[:2]
            self.signals.error.emit((exctype, value, traceback.format_exc()))
        else:
            self.signals.result.emit(result)
        finally:
            self.signals.finished.emit()

class TaskManager(QObject):
    def __init__(self):
        super().__init__()
        self.threadpool = QThreadPool()
        self.active_workers = OrderedDict()
        self.worker_state = OrderedDict()

    def run_task(self, task, *args, on_result=None, on_finished=None, on_error=None, on_progress=None, on_status=None, **kwargs):
        worker = Worker(task, *args, **kwargs)
        
        if on_result:
            worker.signals.result.connect(on_result)
        if on_finished:
            worker.signals.finished.connect(on_finished)
        if on_error:
            worker.signals.error.connect(on_error)
        if on_progress:
            worker.signals.progress.connect(on_progress)
        if on_status:
            worker.signals.status.connect(on_status)

        # Connect our own finished and error handlers
        worker.signals.finished.connect(lambda: self.task_finished(worker.task_id))
        worker.signals.error.connect(lambda error: self.task_error(worker.task_id, error))
        
        self.active_workers[worker.task_id] = worker
        self.worker_state[worker.task_id] = 'running'
        
        self.threadpool.start(worker)
        return worker.task_id

    def task_finished(self, task_id):
        if task_id in self.active_workers:
            del self.active_workers[task_id]
        self.worker_state[task_id] = 'completed'
        self.cleanup()

    def task_error(self, task_id, error):
        if task_id in self.active_workers:
            del self.active_workers[task_id]
        self.worker_state[task_id] = 'failed'
        self.cleanup()

    def cleanup(self):
        # Keep only the last 100 completed or failed tasks in worker_state
        while len(self.worker_state) > len(self.active_workers) + 100:
            self.worker_state.popitem(last=False)

    def get_active_tasks(self):
        return list(self.active_workers.keys())

    def get_task_state(self, task_id):
        return self.worker_state.get(task_id, 'unknown')

# Create a global instance of TaskManager
task_manager = TaskManager()