# Copyright 2020 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Test build_android_sandboxed."""

import os
import tempfile
import unittest
from unittest import mock
from . import build_android_sandboxed


class BuildAndroidSandboxedTest(unittest.TestCase):

  def testBasic(self):
    build_android_sandboxed.nsjail.__file__ = '/'
    os.chdir('/')
    commands = build_android_sandboxed.build(
        'target_name',
        'release_target',
        'userdebug',
        nsjail_bin='/bin/true',
        chroot='/chroot',
        dist_dir='/dist_dir',
        build_id='0',
        max_cpus=1,
        build_goals=['droid', 'dist'])

    self.assertEqual(
        commands,
        [
            '/bin/true',
            '--env', 'USER=nobody',
            '--config', '/nsjail.cfg',
            '--env', 'BUILD_NUMBER=0',
            '--max_cpus=1',
            '--env', 'DIST_DIR=/dist',
            '--bindmount', '/:/src',
            '--bindmount', '/dist_dir:/dist',
            '--',
            '/src/tools/treble/build/sandbox/build_android_target.sh',
            'target_name-release_target-userdebug',
            '/src',
            'make', '-j', 'droid', 'dist',
        ]
    )

  def testBuildCommand(self):
    build_android_sandboxed.nsjail.__file__ = '/'
    os.chdir('/')
    commands = build_android_sandboxed.build(
        'target_name',
        'release_target',
        'userdebug',
        nsjail_bin='/bin/true',
        command_wrapper='/command/wrapper',
        chroot='/chroot',
        dist_dir='/dist_dir',
        build_id='0',
        max_cpus=1,
        build_goals=['droid', 'dist'])

    self.assertEqual(
        commands,
        [
            '/bin/true',
            '--env', 'USER=nobody',
            '--config', '/nsjail.cfg',
            '--env', 'BUILD_NUMBER=0',
            '--max_cpus=1',
            '--env', 'DIST_DIR=/dist',
            '--bindmount', '/:/src',
            '--bindmount', '/dist_dir:/dist',
            '--',
            '/command/wrapper',
            'target_name-release_target-userdebug',
            '/src',
            'make', '-j', 'droid', 'dist',
        ]
    )

  def testUser(self):
    build_android_sandboxed.nsjail.__file__ = '/'
    os.chdir('/')
    commands = build_android_sandboxed.build(
        'target_name',
        'release_target',
        'user',
        nsjail_bin='/bin/true',
        chroot='/chroot',
        dist_dir='/dist_dir',
        build_id='0',
        max_cpus=1,
        build_goals=['droid', 'dist'])

    self.assertEqual(
        commands,
        [
            '/bin/true',
            '--env', 'USER=nobody',
            '--config', '/nsjail.cfg',
            '--env', 'BUILD_NUMBER=0',
            '--max_cpus=1',
            '--env', 'DIST_DIR=/dist',
            '--bindmount', '/:/src',
            '--bindmount', '/dist_dir:/dist',
            '--',
            '/src/tools/treble/build/sandbox/build_android_target.sh',
            'target_name-release_target-user',
            '/src',
            'make', '-j', 'droid', 'dist',
        ]
    )

  def testExtraBuildGoals(self):
    build_android_sandboxed.nsjail.__file__ = '/'
    os.chdir('/')
    commands = build_android_sandboxed.build(
        'target_name',
        'release_target',
        'userdebug',
        nsjail_bin='/bin/true',
        chroot='/chroot',
        dist_dir='/dist_dir',
        build_id='0',
        max_cpus=1,
        build_goals=['droid', 'dist', 'extra_build_target'])

    self.assertEqual(
        commands,
        [
            '/bin/true',
            '--env', 'USER=nobody',
            '--config', '/nsjail.cfg',
            '--env', 'BUILD_NUMBER=0',
            '--max_cpus=1',
            '--env', 'DIST_DIR=/dist',
            '--bindmount', '/:/src',
            '--bindmount', '/dist_dir:/dist',
            '--',
            '/src/tools/treble/build/sandbox/build_android_target.sh',
            'target_name-release_target-userdebug',
            '/src',
            'make', '-j', 'droid', 'dist',
            'extra_build_target'
        ]
    )

  def testSkipBuildTag(self):
    TEST_CONFIG_XML = """<config>
      <target name="target_skip" tags="skip">
        <build_config>
          <goal name="droid"/>
        </build_config>
      </target>
    </config>
    """
    with tempfile.NamedTemporaryFile('w+t') as test_config:
      test_config.write(TEST_CONFIG_XML)
      test_config.flush()
      build_android_sandboxed.nsjail.__file__ = '/'
      os.chdir('/')
      skip_commands = build_android_sandboxed.build(
        'target_skip',
        'release_target',
        'userdebug',
        nsjail_bin='/bin/true',
        chroot='/chroot',
        dist_dir='/dist_dir',
        build_id='0',
        max_cpus=1,
        build_goals=[],
        config_file=test_config.name)
      self.assertFalse(skip_commands)

  def testEnv(self):
    build_android_sandboxed.nsjail.__file__ = '/'
    os.chdir('/')
    commands = build_android_sandboxed.build(
        'target_name',
        'release_target',
        'userdebug',
        nsjail_bin='/bin/true',
        chroot='/chroot',
        dist_dir='/dist_dir',
        build_id='0',
        max_cpus=1,
        build_goals=['droid', 'dist'],
        env=['first_env_var=first_value', 'second_env_var=second_value'])

    self.assertEqual(
        commands,
        [
            '/bin/true',
            '--env', 'USER=nobody',
            '--config', '/nsjail.cfg',
            '--env', 'BUILD_NUMBER=0',
            '--max_cpus=1',
            '--env', 'DIST_DIR=/dist',
            '--bindmount', '/:/src',
            '--bindmount', '/dist_dir:/dist',
            '--env', 'first_env_var=first_value',
            '--env', 'second_env_var=second_value',
            '--',
            '/src/tools/treble/build/sandbox/build_android_target.sh',
            'target_name-release_target-userdebug',
            '/src',
            'make', '-j', 'droid', 'dist',
        ]
    )

  def testRecursiveCopyRenaming(self):
    with tempfile.TemporaryDirectory() as tmpdir:
      source_dir = os.path.join(tmpdir, 'source')
      target_dir = os.path.join(tmpdir, 'target')
      os.makedirs(source_dir)
      os.makedirs(target_dir)

      # Create files in source
      # 1. File with '-nobody' in name (should be renamed)
      file1 = os.path.join(source_dir, 'essi_64-target_files-nobody.zip')
      with open(file1, 'w') as f:
        f.write('content1')

      # 2. File without 'nobody' in name
      file2 = os.path.join(source_dir, 'other_file.txt')
      with open(file2, 'w') as f:
        f.write('content2')

      # 3. Subdir with '-nobody' in name (should be renamed)
      subdir = os.path.join(source_dir, 'dir-nobody')
      os.makedirs(subdir)
      file3 = os.path.join(subdir, 'file-nobody.txt')
      with open(file3, 'w') as f:
        f.write('content3')

      # 4. Subdir with 'nobody' but no leading dash (should NOT be renamed)
      subdir_no_dash = os.path.join(source_dir, 'dir_nobody')
      os.makedirs(subdir_no_dash)
      file4 = os.path.join(subdir_no_dash, 'file_nobody.txt')
      with open(file4, 'w') as f:
        f.write('content4')

      # Call _recursive_copy with renaming
      build_android_sandboxed._recursive_copy(source_dir, target_dir, '-nobody', '-12345')

      # Verify target files
      # 1. renamed file
      target_file1 = os.path.join(target_dir, 'essi_64-target_files-12345.zip')
      self.assertTrue(os.path.exists(target_file1))
      with open(target_file1, 'r') as f:
        self.assertEqual(f.read(), 'content1')
      self.assertFalse(os.path.exists(os.path.join(target_dir, 'essi_64-target_files-nobody.zip')))

      # 2. unchanged file
      target_file2 = os.path.join(target_dir, 'other_file.txt')
      self.assertTrue(os.path.exists(target_file2))

      # 3. renamed subdir and its renamed content
      target_subdir = os.path.join(target_dir, 'dir-12345')
      self.assertTrue(os.path.exists(target_subdir))
      target_file3 = os.path.join(target_subdir, 'file-12345.txt')
      self.assertTrue(os.path.exists(target_file3))
      with open(target_file3, 'r') as f:
        self.assertEqual(f.read(), 'content3')

      # 4. unchanged subdir (no dash) and its unchanged content
      target_subdir_no_dash = os.path.join(target_dir, 'dir_nobody')
      self.assertTrue(os.path.exists(target_subdir_no_dash))
      target_file4 = os.path.join(target_subdir_no_dash, 'file_nobody.txt')
      self.assertTrue(os.path.exists(target_file4))
      with open(target_file4, 'r') as f:
        self.assertEqual(f.read(), 'content4')

  @mock.patch.object(build_android_sandboxed, '_recursive_copy')
  def testAbfsWithBuildId(self, mock_copy):
    build_android_sandboxed.nsjail.__file__ = '/'
    os.chdir('/')
    commands = build_android_sandboxed.build(
        'target_name',
        'release_target',
        'userdebug',
        nsjail_bin='/bin/true',
        chroot='/chroot',
        dist_dir='/dist_dir',
        build_id='123456',
        max_cpus=1,
        build_goals=['droid', 'dist'],
        use_abfs=True,
        abfs_dist_dir='/abfs_dist_dir')

    # We expect BUILD_NUMBER to NOT be in the commands.
    self.assertNotIn('BUILD_NUMBER=123456', commands)

    # Verify that _recursive_copy was called with renaming arguments.
    mock_copy.assert_called_once_with('/out/dist', '/abfs_dist_dir', 'abfs-builder', '123456')

if __name__ == '__main__':
  unittest.main()
