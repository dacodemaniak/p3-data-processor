#!/usr/bin/env python3
"""
Auto Init Generator - Génère et met à jour automatiquement les fichiers __init__.py
dans un projet Python en analysant les modules et leurs exports.

Optimisations :
1. Détection précise des exports de niveau module (Classes, Fonctions, Variables).
2. Priorité et respect de la variable __all__ dans les modules sources.

Usage:
    python auto_init_generator_v2.py [chemin_du_projet]
    
Options:
    --dry-run    : Affiche ce qui serait fait sans modifier les fichiers
    --force      : Écrase les __init__.py existants sans confirmation
    --no-backup  : Ne crée pas de backup des fichiers existants
"""

import ast
import os
import shutil
from pathlib import Path
from typing import List, Dict, Set, Optional, Any
from dataclasses import dataclass
import argparse
from datetime import datetime
import sys

# --- Structure de Données ---

@dataclass
class ModuleInfo:
    """Information sur un module Python"""
    name: str
    path: Path
    # Les exports finaux après application de la logique __all__
    exports: List[str] 

# --- Analyse des Modules ---

class PythonModuleAnalyzer:
    """Analyseur de modules Python pour extraire les exports destinés à __init__.py"""
    
    def __init__(self):
        # Dossiers standards à ignorer
        self.excluded_dirs = {
            '__pycache__', '.git', '.venv', 'venv', 'env', 
            '.pytest_cache', '.mypy_cache', 'node_modules',
            'build', 'dist', '*.egg-info'
        }
        # Fichiers standards à ignorer
        self.excluded_files = {'setup.py', 'conftest.py'}
    
    def analyze_file(self, file_path: Path) -> Optional[ModuleInfo]:
        """
        Analyse un fichier Python et extrait ses exports de niveau module.
        Priorise la variable __all__.
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            tree = ast.parse(content, filename=str(file_path))
            
            classes: List[str] = []
            functions: List[str] = []
            variables: List[str] = []
            exports_from_all: Optional[List[str]] = None
            
            # Parcourir uniquement les nœuds de plus haut niveau (enfants directs du Module)
            for node in tree.body:
                
                # Classes
                if isinstance(node, ast.ClassDef):
                    if not node.name.startswith('_'):
                        classes.append(node.name)
                
                # Fonctions de niveau module (correction : n'inclut plus les méthodes de classe)
                elif isinstance(node, ast.FunctionDef):
                    if not node.name.startswith('_'):
                        functions.append(node.name)
                
                # Variables et détection de __all__
                elif isinstance(node, ast.Assign):
                    for target in node.targets:
                        if isinstance(target, ast.Name):
                            
                            # Détection de __all__ (priorité absolue)
                            if target.id == '__all__':
                                if isinstance(node.value, (ast.List, ast.Tuple)):
                                    exports_from_all = []
                                    # Extrait les noms (str) de la liste/tuple
                                    for element in node.value.elts:
                                        # ast.Constant est utilisé à partir de Python 3.8
                                        if isinstance(element, ast.Constant) and isinstance(element.value, str):
                                            exports_from_all.append(element.value)
                                        # ast.Str est pour les versions antérieures à 3.8
                                        elif isinstance(element, ast.Str): 
                                             exports_from_all.append(element.s)
                            
                            # Autres variables de module (convention : ne garder que les CONSTANTES non privées)
                            elif not target.id.startswith('_') and target.id.isupper():
                                variables.append(target.id)

            # --- Détermination des Exports Finaux ---
            if exports_from_all is not None:
                # Si __all__ est défini, on filtre les éléments pour s'assurer qu'ils existent
                # dans les listes de classes/fonctions/variables détectées.
                all_defined = set(classes + functions + variables)
                final_exports = [name for name in exports_from_all if name in all_defined]
            else:
                # Sinon, on exporte tout ce qui a été détecté
                final_exports = classes + functions + variables
            
            return ModuleInfo(
                name=file_path.stem,
                path=file_path,
                exports=sorted(set(final_exports)),
            )
        
        except SyntaxError as e:
            print(f"⚠️  Erreur de syntaxe dans {file_path}: {e}", file=sys.stderr)
            return None
        except Exception as e:
            print(f"⚠️  Erreur lors de l'analyse de {file_path}: {e}", file=sys.stderr)
            return None
    
    def scan_directory(self, directory: Path) -> Dict[Path, List[ModuleInfo]]:
        """Scanne un répertoire et retourne les modules par package"""
        packages = {}
        
        for root, dirs, files in os.walk(directory):
            # Exclure les dossiers ignorés
            dirs[:] = [d for d in dirs if d not in self.excluded_dirs]
            
            root_path = Path(root)
            
            # Vérifier si c'est un package (doit contenir un __init__.py ou être le dossier racine du scan)
            is_package = ('__init__.py' in files) or (root_path == directory)
            
            if not is_package:
                continue
                
            python_files = [
                root_path / f for f in files 
                if f.endswith('.py') 
                and f != '__init__.py' 
                and f not in self.excluded_files
            ]
            
            modules = []
            for py_file in python_files:
                module_info = self.analyze_file(py_file)
                if module_info and module_info.exports: # Ne conserver que les modules ayant des exports
                    modules.append(module_info)
            
            if modules:
                packages[root_path] = modules
        
        return packages

# --- Génération du Fichier ---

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
        
        try:
            rel_path = package_path.relative_to(project_root)
            package_name = '.'.join(rel_path.parts) or project_root.name
        except ValueError:
            package_name = package_path.name
        
        lines = [
            '"""',
            f'Package: {package_name}',
            '',
            f'Auto-generated on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}',
            '"""',
            ''
        ]
        
        # Imports
        all_exports: Set[str] = set()
        
        for module in modules:
            exports = module.exports
            
            if exports:
                # Import du module
                lines.append(f'from .{module.name} import (')
                # Les exports sont déjà triés par l'analyseur
                for export in exports:
                    lines.append(f'    {export},')
                    all_exports.add(export)
                lines.append(')')
                lines.append('')
        
        # __all__
        if all_exports:
            lines.append('')
            lines.append('__all__ = [')
            for export in sorted(list(all_exports)):
                lines.append(f'    "{export}",')
            lines.append(']')
        
        return '\n'.join(lines) + '\n'
    
    def backup_file(self, file_path: Path):
        """Crée un backup d'un fichier existant"""
        if not self.no_backup and file_path.exists():
            backup_path = file_path.with_suffix('.py.bak')
            counter = 1
            while backup_path.exists():
                # Évite d'écraser un backup existant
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
        
        # Vérifier si le contenu généré est vide (cas où le package est vide)
        if not content.strip():
            # Si le fichier existe et qu'il n'y a rien à exporter, ne rien faire
            if init_path.exists():
                return
            # Si le fichier n'existe pas, créer un fichier vide si le dossier est un package
            # (non implémenté ici pour rester simple, on se concentre sur les exports)
            return

        
        # Vérifier si le fichier existe
        exists = init_path.exists()
        
        if exists and not self.force:
            print(f"\n📄 {init_path.relative_to(project_root)}")
            print(f"  ⚠️  Le fichier existe déjà. Utilisez **--force** pour écraser.")
            return
        
        if self.dry_run:
            print(f"\n📄 {init_path.relative_to(project_root)}")
            print(f"  {'📝 Serait créé' if not exists else '✏️  Serait mis à jour'}")
            print(f"  📊 Exports: {len(list(set(e for m in modules for e in m.exports)))}")
            return
        
        # Backup si nécessaire
        if exists:
            self.backup_file(init_path)
        
        # Écrire le fichier
        with open(init_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"\n📄 {init_path.relative_to(project_root)}")
        print(f"  {'✅ Créé' if not exists else '✅ Mis à jour'}")
        print(f"  📊 Exports: {len(list(set(e for m in modules for e in m.exports)))}")


# --- Point d'Entrée ---

def main():
    """Point d'entrée du script"""
    
    parser = argparse.ArgumentParser(
        description='Génère automatiquement les fichiers __init__.py pour un projet Python',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples:
  python auto_init_generator_v2.py .
  python auto_init_generator_v2.py src/myproject --dry-run
  python auto_init_generator_v2.py . --force --no-backup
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
        print("\n⚠️  Aucun package Python trouvé avec des exports.")
        return 0
    
    print(f"\n📦 {len(packages)} package(s) trouvé(s) avec des exports à générer.")
    
    # Générer les __init__.py
    generator = InitFileGenerator(
        dry_run=args.dry_run,
        force=args.force,
        no_backup=args.no_backup
    )
    
    total_exports = 0
    
    for package_path, modules in sorted(packages.items()):
        generator.write_init_file(package_path, modules, project_path)
        total_exports += len(list(set(e for m in modules for e in m.exports)))
    
    # Résumé
    print("\n" + "=" * 60)
    print(f"📊 Résumé:")
    print(f"  • Packages traités: {len(packages)}")
    print(f"  • Exports totaux générés: {total_exports}")
    
    if args.dry_run:
        print(f"\n💡 Exécutez sans --dry-run pour appliquer les changements")
    
    return 0


if __name__ == '__main__':
    exit(main())