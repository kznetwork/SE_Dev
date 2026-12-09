import sys
from collections import deque
from pathlib import Path

from PyQt6.QtCore import QLockFile, QThread, Qt, pyqtSignal
from PyQt6.QtGui import QCloseEvent, QFont
from PyQt6.QtWidgets import (
  QApplication,
  QFrame,
  QHBoxLayout,
  QLabel,
  QLineEdit,
  QListView,
  QListWidget,
  QListWidgetItem,
  QMainWindow,
  QPlainTextEdit,
  QPushButton,
  QSplitter,
  QVBoxLayout,
  QWidget,
)

from workflow_queue import QueueEntry, load_queue, save_queue
from workflow_runner import DEFAULT_REQUIREMENT, PROJECT, WorkflowError, run_workflow


STAGES = {
  "analyst_designer": "분석·설계",
  "implementer": "구현·빌드",
  "tester": "테스트·실행 확인",
  "debugger": "디버깅",
  "reviewer": "코드 리뷰",
  "deployer": "배포 준비 검토",
}
STAGE_STATES = {
  "pending": ("", "대기"),
  "running": ("", "진행 중"),
  "completed": ("✓", "완료"),
  "skipped": ("–", "생략"),
  "failed": ("!", "실패"),
}
QUEUE_STATES = {
  "pending": "대기",
  "running": "진행 중",
  "completed": "완료",
  "failed": "실패 · 재시도 가능",
}
STYLES = """
QMainWindow, QWidget#surface {
  background: #f4f6fa;
  color: #19243a;
}
QFrame#inputPanel, QFrame#stagePanel {
  background: #ffffff;
  border: 1px solid #dfe5ee;
  border-radius: 12px;
}
QLabel#title {
  font-size: 25px;
  font-weight: 700;
  color: #19243a;
}
QLabel#sectionTitle {
  font-size: 15px;
  font-weight: 700;
  color: #19243a;
}
QLabel#inputNote { color: #526079; }
QLabel#queueNotice { color: #a02736; }
QLabel#selectedRequirement { color: #19243a; }
QLabel#mainStatus {
  font-weight: 700;
  color: #526079;
}
QLabel#mainStatus[phase="running"] { color: #244b9b; }
QLabel#mainStatus[phase="completed"] { color: #176137; }
QLabel#mainStatus[phase="failed"] { color: #a02736; }
QLabel#marker {
  border: 1px solid #8290a6;
  border-radius: 5px;
  font-weight: 700;
  color: #526079;
}
QLabel#marker[phase="running"] {
  border-color: #315bc2;
  background: #eaf0ff;
}
QLabel#marker[phase="completed"] {
  border-color: #23814c;
  background: #23814c;
  color: white;
}
QLabel#marker[phase="failed"] {
  border-color: #b33649;
  background: #fbeef0;
  color: #a02736;
}
QLabel#stageName { color: #19243a; }
QLabel#stageState { color: #526079; }
QLabel#stageState[phase="completed"] { color: #176137; }
QLabel#stageState[phase="running"] { color: #244b9b; }
QLabel#stageState[phase="failed"] { color: #a02736; }
QLineEdit, QPlainTextEdit, QListWidget {
  background: #ffffff;
  color: #19243a;
  border: 1px solid #b8c3d4;
  border-radius: 6px;
  padding: 7px 9px;
}
QLineEdit:focus, QPlainTextEdit:focus, QListWidget:focus { border: 1px solid #315bc2; }
QListWidget::item { padding: 8px 4px; border-bottom: 1px solid #e7ecf3; }
QListWidget::item:selected { color: #19366c; background: #eaf0ff; }
QLineEdit:disabled { background: #edf0f5; color: #526079; }
QPushButton {
  background: #315bc2;
  color: #ffffff;
  border: 1px solid #315bc2;
  border-radius: 6px;
  padding: 8px 17px;
  font-weight: 700;
}
QPushButton:hover, QPushButton:focus {
  background: #244b9b;
  border-color: #244b9b;
}
QPushButton:disabled { background: #65748f; border-color: #65748f; }
"""


def set_phase(label: QLabel, phase: str) -> None:
  label.setProperty("phase", phase)
  label.style().unpolish(label)
  label.style().polish(label)


class StageRow(QWidget):
  def __init__(self, name: str) -> None:
    super().__init__()
    self.name = name
    self.marker = QLabel()
    self.marker.setObjectName("marker")
    self.marker.setAlignment(Qt.AlignmentFlag.AlignCenter)
    self.marker.setFixedSize(20, 20)
    name_label = QLabel(name)
    name_label.setObjectName("stageName")
    self.state = QLabel()
    self.state.setObjectName("stageState")
    self.state.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

    layout = QHBoxLayout(self)
    layout.setContentsMargins(0, 3, 0, 3)
    layout.setSpacing(10)
    layout.addWidget(self.marker)
    layout.addWidget(name_label, 1)
    layout.addWidget(self.state)
    self.set_status("pending")

  def set_status(self, status: str) -> None:
    symbol, text = STAGE_STATES[status]
    self.marker.setText(symbol)
    self.state.setText(text)
    self.state.setAccessibleName(f"{self.name} {text}")
    set_phase(self.marker, status)
    set_phase(self.state, status)


class WorkflowThread(QThread):
  progress = pyqtSignal(str, str, str)

  def __init__(self, requirement: str, parent: QWidget) -> None:
    super().__init__(parent)
    self.requirement = requirement
    self.error_message: str | None = None

  def run(self) -> None:
    try:
      run_workflow(self.requirement, self.progress.emit)
    except WorkflowError as error:
      self.error_message = str(error) or "Codex 작업을 완료하지 못했습니다."
    except Exception as error:
      self.error_message = f"실행 중 오류가 발생했습니다. {error}"


class WorkflowWindow(QMainWindow):
  def __init__(self, queue_path: Path = PROJECT / ".workflow-queue.json") -> None:
    super().__init__()
    self.queue_path = queue_path
    self.queue_lock = QLockFile(str(queue_path) + ".lock")
    self.queue_lock.setStaleLockTime(0)
    self.entries: list[QueueEntry] = []
    self.batch: deque[int] = deque()
    self.active_index: int | None = None
    self.thread: WorkflowThread | None = None
    self.storage_ready = False
    self.unsaved = False
    self.setWindowTitle("배송비 개발 워크플로")
    self.resize(1020, 670)
    self.setMinimumSize(700, 530)

    surface = QWidget()
    surface.setObjectName("surface")
    self.setCentralWidget(surface)
    layout = QVBoxLayout(surface)
    layout.setContentsMargins(24, 20, 24, 20)
    layout.setSpacing(14)
    title = QLabel("배송비 개발 워크플로")
    title.setObjectName("title")
    layout.addWidget(title)

    splitter = QSplitter(Qt.Orientation.Horizontal)
    splitter.setChildrenCollapsible(False)
    splitter.addWidget(self.make_queue_panel())
    splitter.addWidget(self.make_detail_panel())
    splitter.setSizes([350, 610])
    splitter.setStretchFactor(1, 1)
    layout.addWidget(splitter, 1)

    self.queue.currentRowChanged.connect(self.refresh_detail)
    self.open_queue()
    self.update_controls()
    self.requirement.setFocus()

  def make_queue_panel(self) -> QFrame:
    panel = QFrame()
    panel.setObjectName("inputPanel")
    panel.setMinimumWidth(285)
    layout = QVBoxLayout(panel)
    layout.setContentsMargins(16, 12, 16, 12)
    layout.setSpacing(10)
    title = QLabel("요구사항 목록")
    title.setObjectName("sectionTitle")
    layout.addWidget(title)

    self.queue = QListWidget()
    self.queue.setAccessibleName("요구사항 목록")
    self.queue.setWordWrap(True)
    self.queue.setResizeMode(QListView.ResizeMode.Adjust)
    layout.addWidget(self.queue, 1)

    self.requirement = QLineEdit()
    self.requirement.setPlaceholderText("다음 요구사항을 입력하세요")
    self.requirement.setAccessibleName("새 요구사항")
    self.submit = QPushButton("추가")
    self.submit.clicked.connect(self.add_requirement)
    self.requirement.returnPressed.connect(self.add_requirement)
    self.requirement.textChanged.connect(self.update_controls)
    requirement_label = QLabel("새 요구사항")
    requirement_label.setBuddy(self.requirement)
    requirement_label.setObjectName("sectionTitle")
    layout.addWidget(requirement_label)
    input_row = QHBoxLayout()
    input_row.addWidget(self.requirement, 1)
    input_row.addWidget(self.submit)
    layout.addLayout(input_row)

    self.start = QPushButton("작업 시작")
    self.start.clicked.connect(self.start_workflow)
    layout.addWidget(self.start)
    input_note = QLabel("작업을 시작하면 로그인된 Codex가 이 예제의 코드와 테스트를 변경합니다.")
    input_note.setObjectName("inputNote")
    input_note.setWordWrap(True)
    layout.addWidget(input_note)
    self.queue_notice = QLabel()
    self.queue_notice.setObjectName("queueNotice")
    self.queue_notice.setTextFormat(Qt.TextFormat.PlainText)
    self.queue_notice.setWordWrap(True)
    self.queue_notice.hide()
    layout.addWidget(self.queue_notice)
    return panel

  def make_detail_panel(self) -> QWidget:
    panel = QWidget()
    layout = QVBoxLayout(panel)
    layout.setContentsMargins(8, 0, 0, 0)
    layout.setSpacing(12)

    stage_panel = QFrame()
    stage_panel.setObjectName("stagePanel")
    stage_layout = QVBoxLayout(stage_panel)
    stage_layout.setContentsMargins(16, 12, 16, 12)
    stage_layout.setSpacing(3)
    stage_header = QHBoxLayout()
    stage_heading = QLabel("진행 단계")
    stage_heading.setObjectName("sectionTitle")
    self.status = QLabel()
    self.status.setObjectName("mainStatus")
    self.set_main_status("대기", "pending")
    stage_header.addWidget(stage_heading, 1)
    stage_header.addWidget(self.status)
    stage_layout.addLayout(stage_header)
    self.selected_requirement = QLabel("목록에서 요구사항을 선택하세요.")
    self.selected_requirement.setObjectName("selectedRequirement")
    self.selected_requirement.setTextFormat(Qt.TextFormat.PlainText)
    self.selected_requirement.setWordWrap(True)
    stage_layout.addWidget(self.selected_requirement)
    self.stage_rows = {}
    for stage, name in STAGES.items():
      row = StageRow(name)
      row.setToolTip(stage)
      self.stage_rows[stage] = row
      stage_layout.addWidget(row)
    layout.addWidget(stage_panel)

    log_label = QLabel("실행 로그")
    log_label.setObjectName("sectionTitle")
    layout.addWidget(log_label)
    self.log = QPlainTextEdit()
    self.log.setReadOnly(True)
    self.log.setAccessibleName("실행 로그")
    self.log.setMaximumBlockCount(600)
    layout.addWidget(self.log, 1)
    return panel

  def open_queue(self) -> None:
    if not self.queue_lock.tryLock(0):
      self.show_notice("요구사항 목록을 잠글 수 없습니다. 이미 열린 창이나 폴더 쓰기 권한을 확인하세요.")
      return
    try:
      self.entries = load_queue(self.queue_path)
    except (OSError, ValueError) as error:
      self.show_notice(f"요구사항 목록을 읽을 수 없습니다. {error}")
      return
    self.storage_ready = True
    for index in range(len(self.entries)):
      self.queue.addItem(QListWidgetItem())
      self.update_queue_item(index)
    if self.entries:
      self.queue.setCurrentRow(0)
    else:
      self.requirement.setText(DEFAULT_REQUIREMENT)

  def show_notice(self, message: str) -> None:
    self.queue_notice.setText(message)
    self.queue_notice.setVisible(bool(message))

  def persist_queue(self) -> bool:
    try:
      save_queue(self.queue_path, self.entries)
    except (OSError, ValueError) as error:
      self.unsaved = True
      self.show_notice(f"요구사항 목록 저장 실패. {error}")
      return False
    self.unsaved = False
    self.show_notice("")
    return True

  def update_queue_item(self, index: int) -> None:
    entry = self.entries[index]
    item = self.queue.item(index)
    item.setFlags(Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsEnabled)
    item.setCheckState(Qt.CheckState.Checked if entry.status == "completed" else Qt.CheckState.Unchecked)
    item.setText(f"{entry.requirement}\n{QUEUE_STATES[entry.status]}")
    item.setToolTip(entry.requirement)

  def add_requirement(self) -> None:
    requirement = self.requirement.text().strip()
    if not self.storage_ready or not requirement:
      return
    self.entries.append(QueueEntry(requirement))
    if not self.persist_queue():
      self.entries.pop()
      return
    index = len(self.entries) - 1
    self.queue.addItem(QListWidgetItem())
    self.update_queue_item(index)
    if self.thread is None:
      self.queue.setCurrentRow(index)
    self.requirement.clear()
    self.requirement.setFocus()

  def set_main_status(self, text: str, phase: str) -> None:
    self.status.setText(text)
    set_phase(self.status, phase)

  def update_controls(self) -> None:
    self.requirement.setEnabled(self.storage_ready)
    self.submit.setEnabled(self.storage_ready and bool(self.requirement.text().strip()))
    waiting = any(entry.status in {"pending", "failed"} for entry in self.entries)
    self.start.setEnabled(self.storage_ready and self.thread is None and waiting)

  def refresh_detail(self, index: int) -> None:
    entry = self.entries[index] if index >= 0 else None
    status = entry.status if entry else "pending"
    self.set_main_status(QUEUE_STATES[status], status)
    self.selected_requirement.setText(entry.requirement if entry else "목록에서 요구사항을 선택하세요.")
    stages = entry.stages if entry else {}
    for stage, row in self.stage_rows.items():
      row.set_status(stages.get(stage, "pending"))
    self.log.setPlainText("\n".join(entry.log) if entry else "")
    scroll = self.log.verticalScrollBar()
    scroll.setValue(scroll.maximum())

  def start_workflow(self) -> None:
    if not self.storage_ready or self.thread is not None:
      return
    self.batch = deque(
      index for index, entry in enumerate(self.entries) if entry.status in {"pending", "failed"}
    )
    self.start_next()

  def start_next(self) -> None:
    if not self.batch:
      self.update_controls()
      self.requirement.setFocus()
      return
    index = self.batch.popleft()
    previous = self.entries[index]
    entry = QueueEntry(previous.requirement, status="running", log=previous.log[-599:] + ["작업 시작"])
    self.entries[index] = entry
    if not self.persist_queue():
      self.entries[index] = previous
      self.batch.clear()
      self.update_controls()
      return
    self.active_index = index
    self.update_queue_item(index)
    self.queue.setCurrentRow(index)
    self.refresh_detail(index)
    thread = WorkflowThread(entry.requirement, self)
    thread.progress.connect(self.on_progress)
    thread.finished.connect(self.finish_workflow)
    self.thread = thread
    self.update_controls()
    thread.start()

  def on_progress(self, stage: str, status: str, message: str) -> None:
    index = self.active_index
    if index is None:
      return
    entry = self.entries[index]
    if stage in STAGES and status in STAGE_STATES:
      entry.stages[stage] = status
    if message:
      prefix = f"[{STAGES[stage]}] " if stage in STAGES else ""
      entry.log = entry.log[-599:] + [prefix + message]
    if self.queue.currentRow() == index:
      self.refresh_detail(index)
    self.persist_queue()

  def finish_workflow(self) -> None:
    thread = self.thread
    index = self.active_index
    if thread is None or index is None:
      return
    entry = self.entries[index]
    self.thread = None
    self.active_index = None
    if thread.error_message is None:
      entry.status = "completed"
    else:
      entry.status = "failed"
      if not entry.log or not entry.log[-1].endswith(thread.error_message):
        entry.log = entry.log[-599:] + [thread.error_message]
      self.batch.clear()
    saved = self.persist_queue()
    self.update_queue_item(index)
    if self.queue.currentRow() == index:
      self.refresh_detail(index)
    thread.deleteLater()
    if not saved:
      self.batch.clear()
    self.start_next()

  def closeEvent(self, event: QCloseEvent) -> None:
    if self.thread is not None:
      self.show_notice("작업이 끝나면 창을 닫을 수 있습니다.")
      event.ignore()
      return
    if self.storage_ready and self.unsaved:
      self.persist_queue()
    self.queue_lock.unlock()
    super().closeEvent(event)


def main() -> int:
  app = QApplication(sys.argv)
  app.setFont(QFont("Malgun Gothic", 10))
  app.setStyleSheet(STYLES)
  window = WorkflowWindow()
  window.show()
  return app.exec()


if __name__ == "__main__":
  raise SystemExit(main())
