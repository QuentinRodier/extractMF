#! /usr/bin/python3
# coding: utf-8

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List, Optional


@dataclass
class Config:
    models: List[str] = field(default_factory=lambda: ['arome'])
    domains: List[str] = field(default_factory=lambda: ['polynesie'])
    date_start: str = '20180501'
    date_end: str = '20180531'
    dates: Optional[List[str]] = None
    vconf: str = '3dvarfr'
    run_hours: List[str] = field(default_factory=lambda: [f'{i:02d}' for i in range(24)])
    terms: List[str] = field(default_factory=lambda: [f'{i:02d}' for i in range(48)])
    n_workers: Optional[int] = None
    zoom: Optional[List[float]] = None

    def generate_file_list(self) -> List[List[str]]:
        files = []
        if self.dates:
            date_strs = self.dates
        else:
            start = datetime.strptime(self.date_start, '%Y%m%d')
            end = datetime.strptime(self.date_end, '%Y%m%d')
            current = start
            date_strs = []
            while current <= end:
                date_strs.append(current.strftime('%Y%m%d'))
                current += timedelta(days=1)
        for date_str in date_strs:
            for run_hour in self.run_hours:
                date_hour = f'{date_str}{run_hour}'
                for term in self.terms:
                    for model in self.models:
                        for domain in self.domains:
                            files.append([model, domain, date_hour, term, self.vconf])
        return files


_current_config: Optional[Config] = None


def get_config() -> Config:
    global _current_config
    if _current_config is None:
        _current_config = Config()
    return _current_config


def user_list_of_files():
    global _current_config
    _current_config = Config(
        models=['arome'],
        domains=['franmgsp'],
        dates=['20250625'],
        #date_start='20250625',
        #date_end='20250625',
        #run_hours=[f"{i:02d}" for i in range(24)],
        run_hours=['23'],
        vconf=['3dvarfr'],
        #terms=[f"{i:02d}" for i in range(21)],
        terms=["00"],
        zoom=[-8.5, 42.5, 2, 51],
    )
    return _current_config.generate_file_list()
