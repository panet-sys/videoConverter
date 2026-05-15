"""
プリセット管理ダイアログ（並び替え・編集・削除）
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from .preset_edit_dialog import PresetEditDialog


class PresetManagerDialog(tk.Toplevel):
    """ユーザープリセットの管理（並び替え・編集・削除）モーダルダイアログ"""

    def __init__(self, parent, preset_manager, on_close_callback=None):
        super().__init__(parent)
        self.preset_manager = preset_manager
        self.on_close_callback = on_close_callback

        self.title("プリセットの管理")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self._create_widgets()
        self._refresh_list()

        self.update_idletasks()
        pw, ph = parent.winfo_width(), parent.winfo_height()
        px, py = parent.winfo_rootx(), parent.winfo_rooty()
        w, h = self.winfo_width(), self.winfo_height()
        self.geometry(f"+{px + (pw - w)//2}+{py + (ph - h)//2}")

        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _create_widgets(self):
        frame = ttk.Frame(self, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="ユーザープリセット").pack(anchor=tk.W)

        list_frame = ttk.Frame(frame)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(4, 8))

        self.listbox = tk.Listbox(list_frame, width=36, height=10, selectmode=tk.SINGLE,
                                  activestyle="dotbox")
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.listbox.yview)
        scrollbar.pack(side=tk.LEFT, fill=tk.Y)
        self.listbox.config(yscrollcommand=scrollbar.set)

        order_frame = ttk.Frame(list_frame)
        order_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(6, 0))
        ttk.Button(order_frame, text="↑ 上へ", command=self._move_up, width=8).pack(pady=(0, 4))
        ttk.Button(order_frame, text="↓ 下へ", command=self._move_down, width=8).pack()

        action_frame = ttk.Frame(frame)
        action_frame.pack(fill=tk.X, pady=(0, 4))
        ttk.Button(action_frame, text="編集",       command=self._edit_selected,  width=9).pack(side=tk.LEFT, padx=(0, 3))
        ttk.Button(action_frame, text="削除",       command=self._delete_selected, width=9).pack(side=tk.LEFT, padx=(0, 3))
        ttk.Button(action_frame, text="エクスポート", command=self._export_presets, width=11).pack(side=tk.LEFT, padx=(0, 3))
        ttk.Button(action_frame, text="インポート", command=self._import_presets,  width=11).pack(side=tk.LEFT)

        close_frame = ttk.Frame(frame)
        close_frame.pack(fill=tk.X)
        ttk.Button(close_frame, text="閉じる", command=self._on_close, width=10).pack(side=tk.RIGHT)

    def _refresh_list(self, select_name: str = None):
        self.listbox.delete(0, tk.END)
        for name in self.preset_manager.user_presets:
            self.listbox.insert(tk.END, name)
        if select_name:
            names = list(self.preset_manager.user_presets.keys())
            if select_name in names:
                idx = names.index(select_name)
                self.listbox.selection_set(idx)
                self.listbox.see(idx)
        elif self.listbox.size() > 0:
            self.listbox.selection_set(0)

    def _selected_name(self) -> str | None:
        sel = self.listbox.curselection()
        if not sel:
            return None
        return self.listbox.get(sel[0])

    def _selected_index(self) -> int:
        sel = self.listbox.curselection()
        return sel[0] if sel else -1

    def _move_up(self):
        idx = self._selected_index()
        if idx <= 0:
            return
        names = list(self.preset_manager.user_presets.keys())
        names[idx - 1], names[idx] = names[idx], names[idx - 1]
        self.preset_manager.reorder_user_presets(names)
        self._refresh_list(names[idx - 1])

    def _move_down(self):
        idx = self._selected_index()
        names = list(self.preset_manager.user_presets.keys())
        if idx < 0 or idx >= len(names) - 1:
            return
        names[idx], names[idx + 1] = names[idx + 1], names[idx]
        self.preset_manager.reorder_user_presets(names)
        self._refresh_list(names[idx + 1])

    def _edit_selected(self):
        name = self._selected_name()
        if not name:
            messagebox.showwarning("未選択", "編集するプリセットを選択してください", parent=self)
            return
        dialog = PresetEditDialog(self, self.preset_manager, name)
        self.wait_window(dialog)
        if dialog.saved:
            self._refresh_list(name)

    def _delete_selected(self):
        name = self._selected_name()
        if not name:
            messagebox.showwarning("未選択", "削除するプリセットを選択してください", parent=self)
            return
        if not messagebox.askyesno("削除確認", f"プリセット '{name}' を削除しますか？", parent=self):
            return
        try:
            self.preset_manager.delete_user_preset(name)
            self._refresh_list()
        except Exception as e:
            messagebox.showerror("エラー", str(e), parent=self)

    def _import_presets(self):
        path = filedialog.askopenfilename(
            title="プリセットをインポート",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            parent=self
        )
        if not path:
            return
        try:
            self.preset_manager.import_presets(path)
            self._refresh_list()
            messagebox.showinfo("完了", "プリセットをインポートしました", parent=self)
        except Exception as e:
            messagebox.showerror("エラー", f"インポートに失敗しました:\n{e}", parent=self)

    def _export_presets(self):
        path = filedialog.asksaveasfilename(
            title="プリセットをエクスポート",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            parent=self
        )
        if not path:
            return
        try:
            self.preset_manager.export_presets(path)
            messagebox.showinfo("完了", f"エクスポートしました:\n{path}", parent=self)
        except Exception as e:
            messagebox.showerror("エラー", f"エクスポートに失敗しました:\n{e}", parent=self)

    def _on_close(self):
        if self.on_close_callback:
            self.on_close_callback()
        self.destroy()
