#!/usr/bin/env bash

set -euo pipefail

pip install -r requirements.txt

python manage.py collectstatic --noinput

python manage.py migrate --noinput

python manage.py shell -c "
from core.models import Outlet, MenuItem
from django.core.management import call_command

if not Outlet.objects.exists() and not MenuItem.objects.exists():
    call_command('loaddata', 'initial_data')
    print('Initial data imported successfully.')
else:
    print('Existing menu data preserved.')
"
