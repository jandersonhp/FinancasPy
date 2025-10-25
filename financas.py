import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
from datetime import datetime, timedelta
import calendar

class FinanceManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Gerenciador Financeiro Pessoal")
        self.root.geometry("800x600")
        
        # Carregar dados
        self.load_data()
        
        # Criar abas
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Aba 1: Carteira
        self.create_wallet_tab()
        
        # Aba 2: Cartões
        self.create_cards_tab()
        
        # Aba 3: Despesas Mensais
        self.create_expenses_tab()
        
        # Atualizar displays
        self.update_wallet_display()
        self.update_cards_display()
        self.update_expenses_display()
    
    def load_data(self):
        """Carrega os dados do arquivo JSON ou cria estrutura vazia"""
        self.data_file = "finance_data.json"
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
            except:
                self.data = self.get_default_data()
        else:
            self.data = self.get_default_data()
        
        # Inicializar mês/ano atual se não existir
        current_month_year = datetime.now().strftime("%Y-%m")
        if current_month_year not in self.data['expenses']:
            self.data['expenses'][current_month_year] = []
        if current_month_year not in self.data['cards']:
            self.data['cards'][current_month_year] = self.data['cards'].get('default', [])
    
    def get_default_data(self):
        """Retorna estrutura de dados padrão"""
        return {
            'wallet': {
                'balance': 0.0,
                'history': []
            },
            'cards': {},
            'expenses': {}
        }
    
    def save_data(self):
        """Salva os dados no arquivo JSON"""
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
    
    def create_wallet_tab(self):
        """Cria a aba da carteira"""
        self.wallet_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.wallet_frame, text="Carteira")
        
        # Saldo atual
        ttk.Label(self.wallet_frame, text="Saldo Atual:", font=('Arial', 14, 'bold')).pack(pady=10)
        self.balance_label = ttk.Label(self.wallet_frame, text="R$ 0,00", font=('Arial', 18, 'bold'))
        self.balance_label.pack(pady=5)
        
        # Botões de entrada/saída
        button_frame = ttk.Frame(self.wallet_frame)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="Registrar Entrada", command=self.add_income).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Registrar Saída", command=self.add_expense).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Ver Histórico", command=self.show_history).pack(side='left', padx=5)
        
        # Histórico recente
        ttk.Label(self.wallet_frame, text="Últimas Transações:", font=('Arial', 12, 'bold')).pack(pady=(20, 5))
        
        # Treeview para histórico
        columns = ('Data', 'Tipo', 'Valor', 'Descrição')
        self.history_tree = ttk.Treeview(self.wallet_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.history_tree.heading(col, text=col)
            self.history_tree.column(col, width=120)
        
        self.history_tree.pack(fill='both', expand=True, padx=10, pady=5)
    
    def create_cards_tab(self):
        """Cria a aba dos cartões"""
        self.cards_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.cards_frame, text="Cartões")
        
        # Controles de mês/ano
        month_frame = ttk.Frame(self.cards_frame)
        month_frame.pack(pady=10)
        
        ttk.Label(month_frame, text="Mês/Ano:").pack(side='left')
        self.cards_month_var = tk.StringVar(value=datetime.now().strftime("%Y-%m"))
        self.cards_month_combo = ttk.Combobox(month_frame, textvariable=self.cards_month_var, 
                                            values=self.get_month_year_list(), state="readonly")
        self.cards_month_combo.pack(side='left', padx=5)
        self.cards_month_combo.bind('<<ComboboxSelected>>', self.on_cards_month_changed)
        
        ttk.Button(month_frame, text="Adicionar Cartão", command=self.add_card).pack(side='left', padx=10)
        
        # Treeview para cartões
        columns = ('Cartão', 'Limite Total', 'Limite Usado', 'Disponível', 'Data Fatura', 'Ações')
        self.cards_tree = ttk.Treeview(self.cards_frame, columns=columns, show='headings', height=12)
        
        for col in columns:
            self.cards_tree.heading(col, text=col)
            self.cards_tree.column(col, width=100)
        
        self.cards_tree.pack(fill='both', expand=True, padx=10, pady=5)
    
    def create_expenses_tab(self):
        """Cria a aba de despesas mensais"""
        self.expenses_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.expenses_frame, text="Despesas Mensais")
        
        # Controles de mês/ano
        month_frame = ttk.Frame(self.expenses_frame)
        month_frame.pack(pady=10)
        
        ttk.Label(month_frame, text="Mês/Ano:").pack(side='left')
        self.expenses_month_var = tk.StringVar(value=datetime.now().strftime("%Y-%m"))
        self.expenses_month_combo = ttk.Combobox(month_frame, textvariable=self.expenses_month_var,
                                               values=self.get_month_year_list(), state="readonly")
        self.expenses_month_combo.pack(side='left', padx=5)
        self.expenses_month_combo.bind('<<ComboboxSelected>>', self.on_expenses_month_changed)
        
        ttk.Button(month_frame, text="Adicionar Despesa", command=self.add_monthly_expense).pack(side='left', padx=10)
        
        # Treeview para despesas
        columns = ('Descrição', 'Valor', 'Vencimento', 'Paga', 'Ações')
        self.expenses_tree = ttk.Treeview(self.expenses_frame, columns=columns, show='headings', height=12)
        
        for col in columns:
            self.expenses_tree.heading(col, text=col)
            self.expenses_tree.column(col, width=120)
        
        self.expenses_tree.pack(fill='both', expand=True, padx=10, pady=5)
    
    def get_month_year_list(self):
        """Retorna lista dos últimos 12 meses"""
        months = []
        current = datetime.now()
        for i in range(12):
            date = current - timedelta(days=30*i)
            months.append(date.strftime("%Y-%m"))
        return months
    
    def update_wallet_display(self):
        """Atualiza o display da carteira"""
        balance = self.data['wallet']['balance']
        self.balance_label.config(text=f"R$ {balance:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'))
        
        # Atualizar histórico
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        
        history = self.data['wallet']['history'][-10:]  # Últimas 10 transações
        for transaction in reversed(history):
            self.history_tree.insert('', 'end', values=(
                transaction['date'],
                transaction['type'],
                f"R$ {transaction['amount']:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                transaction['description']
            ))
    
    def update_cards_display(self):
        """Atualiza o display dos cartões"""
        for item in self.cards_tree.get_children():
            self.cards_tree.delete(item)
        
        month_year = self.cards_month_var.get()
        if month_year in self.data['cards']:
            for i, card in enumerate(self.data['cards'][month_year]):
                available = card['limit'] - card['used']
                self.cards_tree.insert('', 'end', iid=i, values=(
                    card['name'],
                    f"R$ {card['limit']:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                    f"R$ {card['used']:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                    f"R$ {available:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                    card['due_date'],
                    "Editar"
                ))
    
    def update_expenses_display(self):
        """Atualiza o display das despesas"""
        for item in self.expenses_tree.get_children():
            self.expenses_tree.delete(item)
        
        month_year = self.expenses_month_var.get()
        if month_year in self.data['expenses']:
            for i, expense in enumerate(self.data['expenses'][month_year]):
                paid = "✓" if expense['paid'] else "✗"
                self.expenses_tree.insert('', 'end', iid=i, values=(
                    expense['description'],
                    f"R$ {expense['amount']:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                    expense['due_date'],
                    paid,
                    "Editar"
                ))
    
    def add_income(self):
        """Adiciona uma entrada de dinheiro"""
        amount = simpledialog.askfloat("Entrada de Dinheiro", "Valor:")
        if amount and amount > 0:
            description = simpledialog.askstring("Entrada de Dinheiro", "Descrição:")
            if description:
                self.data['wallet']['balance'] += amount
                transaction = {
                    'date': datetime.now().strftime("%d/%m/%Y %H:%M"),
                    'type': 'Entrada',
                    'amount': amount,
                    'description': description
                }
                self.data['wallet']['history'].append(transaction)
                self.update_wallet_display()
                self.save_data()
                messagebox.showinfo("Sucesso", "Entrada registrada com sucesso!")
    
    def add_expense(self):
        """Adiciona uma saída de dinheiro"""
        amount = simpledialog.askfloat("Saída de Dinheiro", "Valor:")
        if amount and amount > 0:
            if amount > self.data['wallet']['balance']:
                messagebox.showwarning("Atenção", "Saldo insuficiente!")
                return
            
            description = simpledialog.askstring("Saída de Dinheiro", "Descrição:")
            if description:
                self.data['wallet']['balance'] -= amount
                transaction = {
                    'date': datetime.now().strftime("%d/%m/%Y %H:%M"),
                    'type': 'Saída',
                    'amount': amount,
                    'description': description
                }
                self.data['wallet']['history'].append(transaction)
                self.update_wallet_display()
                self.save_data()
                messagebox.showinfo("Sucesso", "Saída registrada com sucesso!")
    
    def show_history(self):
        """Mostra o histórico completo"""
        history_window = tk.Toplevel(self.root)
        history_window.title("Histórico Completo")
        history_window.geometry("600x400")
        
        columns = ('Data', 'Tipo', 'Valor', 'Descrição')
        tree = ttk.Treeview(history_window, columns=columns, show='headings')
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        tree.pack(fill='both', expand=True, padx=10, pady=10)
        
        for transaction in reversed(self.data['wallet']['history']):
            tree.insert('', 'end', values=(
                transaction['date'],
                transaction['type'],
                f"R$ {transaction['amount']:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                transaction['description']
            ))
    
    def add_card(self):
        """Adiciona um novo cartão"""
        name = simpledialog.askstring("Novo Cartão", "Nome do cartão:")
        if name:
            limit = simpledialog.askfloat("Novo Cartão", "Limite total:")
            if limit:
                due_date = simpledialog.askstring("Novo Cartão", "Data da fatura (dd/mm):")
                if due_date:
                    month_year = self.cards_month_var.get()
                    if month_year not in self.data['cards']:
                        self.data['cards'][month_year] = []
                    
                    card = {
                        'name': name,
                        'limit': limit,
                        'used': 0.0,
                        'due_date': due_date
                    }
                    self.data['cards'][month_year].append(card)
                    self.update_cards_display()
                    self.save_data()
                    messagebox.showinfo("Sucesso", "Cartão adicionado com sucesso!")
    
    def add_monthly_expense(self):
        """Adiciona uma despesa mensal"""
        description = simpledialog.askstring("Nova Despesa", "Descrição:")
        if description:
            amount = simpledialog.askfloat("Nova Despesa", "Valor:")
            if amount:
                due_date = simpledialog.askstring("Nova Despesa", "Data de vencimento (dd/mm):")
                if due_date:
                    month_year = self.expenses_month_var.get()
                    if month_year not in self.data['expenses']:
                        self.data['expenses'][month_year] = []
                    
                    expense = {
                        'description': description,
                        'amount': amount,
                        'due_date': due_date,
                        'paid': False
                    }
                    self.data['expenses'][month_year].append(expense)
                    self.update_expenses_display()
                    self.save_data()
                    messagebox.showinfo("Sucesso", "Despesa adicionada com sucesso!")
    
    def on_cards_month_changed(self, event):
        """Quando o mês é alterado na aba de cartões"""
        self.update_cards_display()
    
    def on_expenses_month_changed(self, event):
        """Quando o mês é alterado na aba de despesas"""
        self.update_expenses_display()

def main():
    root = tk.Tk()
    app = FinanceManager(root)
    root.mainloop()

if __name__ == "__main__":
    main()