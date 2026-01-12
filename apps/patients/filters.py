"""
Patient filters for advanced querying.
"""

import django_filters
from django.db.models import Q
from .models import Patient, SmokingStatus, Gender


class PatientFilter(django_filters.FilterSet):
    """
    Advanced filtering for patients.
    
    Supports filtering by demographics, smoking history, and clinical status.
    """
    
    # Age range filter
    min_age = django_filters.NumberFilter(method='filter_min_age')
    max_age = django_filters.NumberFilter(method='filter_max_age')
    
    # Smoking filters
    min_pack_years = django_filters.NumberFilter(field_name='pack_years', lookup_expr='gte')
    max_pack_years = django_filters.NumberFilter(field_name='pack_years', lookup_expr='lte')
    smoking_status = django_filters.MultipleChoiceFilter(
        choices=SmokingStatus.choices
    )
    
    # Demographics
    gender = django_filters.MultipleChoiceFilter(choices=Gender.choices)
    state = django_filters.CharFilter(field_name='address_state', lookup_expr='iexact')
    
    # Status filters
    is_deceased = django_filters.BooleanFilter(field_name='deceased_boolean')
    
    # Clinical filters
    has_lung_cancer = django_filters.BooleanFilter(field_name='has_lung_cancer')
    ldct_eligible = django_filters.BooleanFilter(field_name='ldct_eligible')
    in_clinical_trial = django_filters.BooleanFilter(field_name='in_clinical_trial')
    
    # Source
    source_dataset = django_filters.CharFilter(lookup_expr='iexact')
    
    class Meta:
        model = Patient
        fields = [
            'gender', 'smoking_status', 'address_state',
            'deceased_boolean', 'source_dataset', 'has_lung_cancer',
            'ldct_eligible', 'in_clinical_trial'
        ]
    
    def filter_min_age(self, queryset, name, value):
        """Filter patients with minimum age."""
        from datetime import date, timedelta
        max_birth_date = date.today() - timedelta(days=value * 365)
        return queryset.filter(birth_date__lte=max_birth_date)
    
    def filter_max_age(self, queryset, name, value):
        """Filter patients with maximum age."""
        from datetime import date, timedelta
        min_birth_date = date.today() - timedelta(days=value * 365)
        return queryset.filter(birth_date__gte=min_birth_date)
