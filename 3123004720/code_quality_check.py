#!/usr/bin/env python
"""
代码质量检查脚本
用于检查项目的代码质量、风格和潜在问题
"""

import ast
import os
import subprocess
import sys
from pathlib import Path


class CodeQualityChecker:
    """代码质量检查器"""
    
    def __init__(self, project_root="."):
        self.project_root = Path(project_root)
        self.python_files = list(self.project_root.glob("*.py"))
        self.issues = []
    
    def check_syntax(self):
        """检查Python语法错误"""
        print("🔍 检查语法错误...")
        syntax_errors = 0
        
        for file_path in self.python_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                ast.parse(content)
                print(f"  ✅ {file_path.name}: 语法正确")
            except SyntaxError as e:
                print(f"  ❌ {file_path.name}: 语法错误 - {e}")
                syntax_errors += 1
            except Exception as e:
                print(f"  ⚠️  {file_path.name}: 检查失败 - {e}")
        
        return syntax_errors == 0
    
    def check_imports(self):
        """检查导入语句"""
        print("\n📦 检查导入语句...")
        import_issues = 0
        
        for file_path in self.python_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                tree = ast.parse(content)
                imports = []
                
                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        for alias in node.names:
                            imports.append(alias.name)
                    elif isinstance(node, ast.ImportFrom):
                        if node.module:
                            imports.append(node.module)
                
                # 检查是否有未使用的导入（简单检查）
                unused_imports = []
                for imp in imports:
                    if imp not in content.replace(f"import {imp}", ""):
                        # 这是一个简化的检查，实际应该更复杂
                        pass
                
                print(f"  📋 {file_path.name}: {len(imports)} 个导入")
                
            except Exception as e:
                print(f"  ⚠️  {file_path.name}: 导入检查失败 - {e}")
                import_issues += 1
        
        return import_issues == 0
    
    def check_code_complexity(self):
        """检查代码复杂度"""
        print("\n🧮 检查代码复杂度...")
        
        for file_path in self.python_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                tree = ast.parse(content)
                
                # 统计函数和类的数量
                functions = 0
                classes = 0
                lines = len(content.splitlines())
                
                for node in ast.walk(tree):
                    if isinstance(node, ast.FunctionDef):
                        functions += 1
                    elif isinstance(node, ast.ClassDef):
                        classes += 1
                
                print(f"  📊 {file_path.name}: {lines} 行, {classes} 个类, {functions} 个函数")
                
                # 简单的复杂度警告
                if lines > 500:
                    print(f"    ⚠️  文件较大 ({lines} 行)")
                if functions > 20:
                    print(f"    ⚠️  函数较多 ({functions} 个)")
                    
            except Exception as e:
                print(f"  ⚠️  {file_path.name}: 复杂度检查失败 - {e}")
    
    def check_docstrings(self):
        """检查文档字符串"""
        print("\n📝 检查文档字符串...")
        
        for file_path in self.python_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                tree = ast.parse(content)
                
                # 检查模块文档字符串
                module_docstring = ast.get_docstring(tree)
                if module_docstring:
                    print(f"  ✅ {file_path.name}: 有模块文档")
                else:
                    print(f"  ⚠️  {file_path.name}: 缺少模块文档")
                
                # 检查类和函数的文档字符串
                classes_with_docs = 0
                classes_total = 0
                functions_with_docs = 0
                functions_total = 0
                
                for node in ast.walk(tree):
                    if isinstance(node, ast.ClassDef):
                        classes_total += 1
                        if ast.get_docstring(node):
                            classes_with_docs += 1
                    elif isinstance(node, ast.FunctionDef):
                        functions_total += 1
                        if ast.get_docstring(node):
                            functions_with_docs += 1
                
                if classes_total > 0:
                    print(f"    📋 类文档覆盖率: {classes_with_docs}/{classes_total} ({classes_with_docs/classes_total*100:.1f}%)")
                if functions_total > 0:
                    print(f"    📋 函数文档覆盖率: {functions_with_docs}/{functions_total} ({functions_with_docs/functions_total*100:.1f}%)")
                    
            except Exception as e:
                print(f"  ⚠️  {file_path.name}: 文档检查失败 - {e}")
    
    def check_naming_conventions(self):
        """检查命名规范"""
        print("\n🏷️  检查命名规范...")
        
        for file_path in self.python_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                tree = ast.parse(content)
                naming_issues = []
                
                for node in ast.walk(tree):
                    if isinstance(node, ast.ClassDef):
                        # 类名应该使用PascalCase
                        if not node.name[0].isupper():
                            naming_issues.append(f"类名 '{node.name}' 应该使用PascalCase")
                    elif isinstance(node, ast.FunctionDef):
                        # 函数名应该使用snake_case
                        if any(c.isupper() for c in node.name) and '_' not in node.name:
                            naming_issues.append(f"函数名 '{node.name}' 应该使用snake_case")
                
                if naming_issues:
                    print(f"  ⚠️  {file_path.name}: {len(naming_issues)} 个命名问题")
                    for issue in naming_issues[:3]:  # 只显示前3个
                        print(f"    - {issue}")
                else:
                    print(f"  ✅ {file_path.name}: 命名规范良好")
                    
            except Exception as e:
                print(f"  ⚠️  {file_path.name}: 命名检查失败 - {e}")
    
    def run_external_tools(self):
        """运行外部代码质量工具"""
        print("\n🔧 运行外部工具...")
        
        # 检查是否安装了常用工具
        tools = {
            'flake8': '代码风格检查',
            'pylint': '代码质量分析',
            'black': '代码格式化检查',
            'mypy': '类型检查'
        }
        
        available_tools = []
        for tool, description in tools.items():
            try:
                result = subprocess.run([tool, '--version'], 
                                      capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    available_tools.append(tool)
                    print(f"  ✅ {tool}: 已安装 ({description})")
                else:
                    print(f"  ❌ {tool}: 未安装 ({description})")
            except (subprocess.TimeoutExpired, FileNotFoundError):
                print(f"  ❌ {tool}: 未安装 ({description})")
        
        # 运行可用的工具
        if 'flake8' in available_tools:
            print("\n  🔍 运行 flake8...")
            try:
                result = subprocess.run(['flake8', '--max-line-length=88', '.'], 
                                      capture_output=True, text=True, timeout=30)
                if result.returncode == 0:
                    print("    ✅ flake8: 无问题发现")
                else:
                    print("    ⚠️  flake8: 发现问题")
                    print(result.stdout[:500])  # 只显示前500字符
            except subprocess.TimeoutExpired:
                print("    ⚠️  flake8: 执行超时")
    
    def generate_report(self):
        """生成质量报告"""
        print("\n" + "="*60)
        print("📊 代码质量检查报告")
        print("="*60)
        
        total_files = len(self.python_files)
        total_lines = 0
        
        for file_path in self.python_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    total_lines += len(f.readlines())
            except:
                pass
        
        print(f"📁 项目统计:")
        print(f"  - Python文件数量: {total_files}")
        print(f"  - 总代码行数: {total_lines}")
        print(f"  - 平均文件大小: {total_lines/total_files:.1f} 行" if total_files > 0 else "")
        
        print(f"\n✅ 检查完成!")
        print(f"💡 建议:")
        print(f"  - 保持良好的文档字符串覆盖率")
        print(f"  - 遵循PEP 8代码风格规范")
        print(f"  - 定期运行代码质量检查工具")
        print(f"  - 考虑添加类型注解提高代码可读性")


def main():
    """主函数"""
    print("🚀 启动代码质量检查...")
    
    checker = CodeQualityChecker()
    
    # 执行各项检查
    checker.check_syntax()
    checker.check_imports()
    checker.check_code_complexity()
    checker.check_docstrings()
    checker.check_naming_conventions()
    checker.run_external_tools()
    checker.generate_report()


if __name__ == "__main__":
    main()
