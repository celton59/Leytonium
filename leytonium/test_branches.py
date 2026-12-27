# Copyright 2020 Andrzej Cichocki

# This file is part of Leytonium.
#
# Leytonium is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# Leytonium is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with Leytonium.  If not, see <http://www.gnu.org/licenses/>.

from . import common
from lagoon.text import git
import pytest

@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    git.init[print]('-b', 'trunk')
    git.config('user.name', 'Ted')
    git.config('user.email', 'ted@example.org')
    git.commit[print]('--allow-empty', '-m', 'base')
    return tmp_path

def test_rename_with_saved_commits(repo, monkeypatch):
    from . import ren
    git.switch[print]('-c', 'topic')
    common.addparents('topic', 'trunk')
    saved = git.rev_parse('HEAD').splitlines()
    common.savecommits(saved)
    monkeypatch.setattr('sys.argv', ['ren', 'new/topic'])
    ren.main()
    assert 'trunk' == common.pb()
    assert saved == common.savedcommits()
    assert not (repo / '.pb' / 'topic slammed').exists()

def test_rename_without_metadata(repo, monkeypatch):
    from . import ren
    monkeypatch.setattr('sys.argv', ['ren', 'main'])
    ren.main()
    assert 'main' == common.thisbranch()

def test_rename_preserves_existing_saved_commits(repo, monkeypatch):
    from . import ren
    common.savecommits(['old'])
    (repo / '.pb' / 'new slammed').write_text('previous\n')
    monkeypatch.setattr('sys.argv', ['ren', 'new'])
    with pytest.raises(SystemExit, match = 'new slammed'):
        ren.main()
    assert 'trunk' == common.thisbranch()
    assert ['old'] == common.savedcommits()
    assert 'previous\n' == (repo / '.pb' / 'new slammed').read_text()
