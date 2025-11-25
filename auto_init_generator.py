#!/usr/bin/env python3
"""
Auto Init Generator - Génère et met à jour automatiquement les fichiers __init__.py
dans un projet Python en analysant les modules et leurs exports.

Usage:
    python auto_init_generator.py [chemin_du_projet]
    
Options:
    --dry-run    : Affiche ce qui serait fait sans modifier les fichiers
    --force      : Écrase les __init__.py existants sans confirmation
    --no-backup  : Ne crée pas de backup des fichiers existants
"""

import ast
import os
import shutil
from pathlib import Path
from typing import List, Dict, Set, Optional
from dataclasses import dataclass
import argparse
from datetime import datetime


@dataclass
class ModuleInfo:
    """Information sur un module Python"""
    name: str
    path: Path
    classes: List[str]
    functions: List[str]
    variables: List[str]
    imports: List[str]


class PythonModuleAnalyzer:
    """Analyseur de modules Python pour extraire les exports"""
    
    def __init__(self):
        self.excluded_dirs = {
            '__pycache__', '.git', '.venv', 'venv', 'env', 
            '.pytest_cache', '.mypy_cache', 'node_modules',
            'build', 'dist', '*.egg-info'
        }
        self.excluded_files = {'setup.py', 'conftest.py'}
    
    def analyze_file(self, file_path: Path) -> Optional[ModuleInfo]:
        """Analyse un fichier Python et extrait ses exports"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            tree = ast.parse(content, filename=str(file_path))
            
            classes = []
            functions = []
            variables = []
            imports = []
            
            for node in ast.walk(tree):
                # Classes
                if isinstance(node, ast.ClassDef):
                    if not node.name.startswith('_'):
                        classes.append(node.name)
                
                # Fonctions (niveau module uniquement)
                elif isinstance(node, ast.FunctionDef):
                    if not node.name.startswith('_'):
                        # Vérifier si c'est une fonction de niveau module
                        for parent in ast.walk(tree):
                            if isinstance(parent, ast.Module):
                                if node in ast.walk(parent):
                                    functions.append(node.name)
                                    break
                
                # Variables (assignments de niveau module)
                elif isinstance(node, ast.Assign):
                    for target in node.targets:
                        if isinstance(target, ast.Name):
                            if not target.id.startswith('_') and target.id.isupper():
                                variables.append(target.id)
            
            module_name = file_path.stem
            
            return ModuleInfo(
                name=module_name,
                path=file_path,
                classes=sorted(set(classes)),
                functions=sorted(set(functions)),
                variables=sorted(set(variables)),
                imports=imports
            )
        
        except SyntaxError as e:
            print(f"⚠️  Erreur de syntaxe dans {file_path}: {e}")
            return None
        except Exception as e:
            print(f"⚠️  Erreur lors de l'analyse de {file_path}: {e}")
            return None
    
    def scan_directory(self, directory: Path) -> Dict[Path, List[ModuleInfo]]:
        """Scanne un répertoire et retourne les modules par package"""
        packages = {}
        
        for root, dirs, files in os.walk(directory):
            # Exclure les dossiers ignorés
            dirs[:] = [d for d in dirs if d not in self.excluded_dirs]
            
            root_path = Path(root)
            
            # Trouver tous les fichiers .py (sauf __init__.py)
            python_files = [
                root_path / f for f in files 
                if f.endswith('.py') 
                and f != '__init__.py' 
                and f not in self.excluded_files
            ]
            
            if python_files:
                modules = []
                for py_file in python_files:
                    module_info = self.analyze_file(py_file)
                    if module_info:
                        modules.append(module_info)
                
                if modules:
                    packages[root_path] = modules
        
        return packages


class InitFileGenerator:
    """Générateur de fichiers __init__.py"""
    
    def __init__(self, dry_run: bool = False, force: bool = False, no_backup: bool = False):
        self.dry_run = dry_run
        self.force = force
        self.no_backup = no_backup
    
    def generate_init_content(
        self, 
        package_path: Path, 
        modules: List[ModuleInfo],
        project_root: Path
    ) -> str:
        """Génère le contenu d'un fichier __init__.py"""
        
        # Calculer le chemin relatif pour la docstring
        try:
            rel_path = package_path.relative_to(project_root)
            package_name = '.'.join(rel_path.parts)
        except ValueError:
            package_name = package_path.name
        
        lines = [
            '"""',
            f'{package_name}',
            '',
            f'Auto-generated on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}',
            '"""',
            ''
        ]
        
        # Imports
        all_exports = []
        
        for module in modules:
            exports = module.classes + module.functions + module.variables
            
            if exports:
                # Import du module
                lines.append(f'from .{module.name} import (')
                for export in exports:
                    lines.append(f'    {export},')
                    all_exports.append(export)
                lines.append(')')
                lines.append('')
        
        # __all__
        if all_exports:
            lines.append('')
            lines.append('__all__ = [')
            for export in sorted(set(all_exports)):
                lines.append(f'    "{export}",')
            lines.append(']')
        
        return '\n'.join(lines) + '\n'
    
    def backup_file(self, file_path: Path):
        """Crée un backup d'un fichier existant"""
        if not self.no_backup and file_path.exists():
            backup_path = file_path.with_suffix('.py.bak')
            counter = 1
            while backup_path.exists():
                backup_path = file_path.with_suffix(f'.py.bak{counter}')
                counter += 1
            shutil.copy2(file_path, backup_path)
            print(f"  📦 Backup créé: {backup_path.name}")
    
    def write_init_file(
        self, 
        package_path: Path, 
        modules: List[ModuleInfo],
        project_root: Path
    ):
        """Écrit un fichier __init__.py"""
        
        init_path = package_path / '__init__.py'
        content = self.generate_init_content(package_path, modules, project_root)
        
        # Vérifier si le fichier existe
        exists = init_path.exists()
        
        if exists and not self.force:
            print(f"\n📄 {init_path.relative_to(project_root)}")
            print(f"  ⚠️  Le fichier existe déjà. Utilisez --force pour écraser.")
            return
        
        if self.dry_run:
            print(f"\n📄 {init_path.relative_to(project_root)}")
            print(f"  {'📝 Serait créé' if not exists else '✏️  Serait mis à jour'}")
            print(f"  📊 Exports: {sum(len(m.classes) + len(m.functions) + len(m.variables) for m in modules)}")
            return
        
        # Backup si nécessaire
        if exists:
            self.backup_file(init_path)
        
        # Écrire le fichier
        with open(init_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"\n📄 {init_path.relative_to(project_root)}")
        print(f"  {'✅ Créé' if not exists else '✅ Mis à jour'}")
        print(f"  📊 Exports: {sum(len(m.classes) + len(m.functions) + len(m.variables) for m in modules)}")


def main():
    """Point d'entrée du script"""
    
    parser = argparse.ArgumentParser(
        description='Génère automatiquement les fichiers __init__.py pour un projet Python',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples:
  python auto_init_generator.py .
  python auto_init_generator.py src/myproject --dry-run
  python auto_init_generator.py . --force --no-backup
        """
    )
    
    parser.add_argument(
        'path',
        nargs='?',
        default='.',
        help='Chemin du projet à analyser (défaut: répertoire courant)'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Affiche ce qui serait fait sans modifier les fichiers'
    )
    parser.add_argument(
        '--force',
        action='store_true',
        help='Écrase les __init__.py existants sans confirmation'
    )
    parser.add_argument(
        '--no-backup',
        action='store_true',
        help='Ne crée pas de backup des fichiers existants'
    )
    
    args = parser.parse_args()
    
    project_path = Path(args.path).resolve()
    
    if not project_path.exists():
        print(f"❌ Le chemin {project_path} n'existe pas")
        return 1
    
    if not project_path.is_dir():
        print(f"❌ {project_path} n'est pas un répertoire")
        return 1
    
    print(f"🔍 Analyse du projet: {project_path}")
    print(f"{'📋 MODE DRY-RUN' if args.dry_run else '✏️  MODE ÉCRITURE'}")
    print("=" * 60)
    
    # Analyser le projet
    analyzer = PythonModuleAnalyzer()
    packages = analyzer.scan_directory(project_path)
    
    if not packages:
        print("\n⚠️  Aucun package Python trouvé dans ce répertoire")
        return 0
    
    print(f"\n📦 {len(packages)} package(s) trouvé(s)")
    
    # Générer les __init__.py
    generator = InitFileGenerator(
        dry_run=args.dry_run,
        force=args.force,
        no_backup=args.no_backup
    )
    
    total_modules = 0
    total_exports = 0
    
    for package_path, modules in sorted(packages.items()):
        generator.write_init_file(package_path, modules, project_path)
        total_modules += len(modules)
        total_exports += sum(
            len(m.classes) + len(m.functions) + len(m.variables) 
            for m in modules
        )
    
    # Résumé
    print("\n" + "=" * 60)
    print(f"📊 Résumé:")
    print(f"  • Packages traités: {len(packages)}")
    print(f"  • Modules analysés: {total_modules}")
    print(f"  • Exports totaux: {total_exports}")
    
    if args.dry_run:
        print(f"\n💡 Exécutez sans --dry-run pour appliquer les changements")
    
    return 0


if __name__ == '__main__':
    exit(main())