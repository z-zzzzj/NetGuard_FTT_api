import time
import pandas as pd
from django.core.management.base import BaseCommand
from django.conf import settings
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
import os

 

# Dataset path - using a sample dataset path
# You should update this path to point to your actual CIC-IDS-2017 dataset
DATASET_PATH = str(settings.BASE_DIR / 'data' / 'raw' / 'CIC-IDS-2017.csv')

class Command(BaseCommand):
    help = 'Starts the network traffic simulation from a CSV file.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dataset',
            type=str,
            help='Path to the CIC-IDS-2017 dataset CSV file',
            default=DATASET_PATH
        )
        parser.add_argument(
            '--dataset_dir',
            type=str,
            help='Directory containing multiple CSV files'
        )
        parser.add_argument(
            '--interval',
            type=float,
            help='Interval between sending records (seconds)',
            default=0.5
        )
        parser.add_argument(
            '--limit',
            type=int,
            help='Maximum number of records to send (0 for unlimited)',
            default=100  # Limit for testing
        )

    def handle(self, *args, **options):
        dataset_path = options.get('dataset')
        dataset_dir = options.get('dataset_dir')
        interval = options['interval']
        limit = options['limit']
        
        self.stdout.write(self.style.SUCCESS('Starting traffic simulation...'))
        
        # Get channel layer
        channel_layer = get_channel_layer()
        if channel_layer is None:
            self.stdout.write(self.style.ERROR('Cannot get channel layer. Is Redis running?'))
            return

        try:
            if dataset_dir:
                import glob
                files = sorted(glob.glob(os.path.join(dataset_dir, '*.csv')))
                if not files:
                    self.stdout.write(self.style.ERROR(f'No CSV files found in {dataset_dir}'))
                    self._create_sample_data(channel_layer, interval, limit)
                    return
                record_count = 0
                for fp in files:
                    if limit > 0 and record_count >= limit:
                        break
                    self.stdout.write(f'Reading {fp}')
                    for chunk in pd.read_csv(fp, chunksize=1, encoding='latin1'):
                        for index, row in chunk.iterrows():
                            if limit > 0 and record_count >= limit:
                                break
                            row.index = row.index.str.strip()
                            traffic_data = row.to_dict()
                            async_to_sync(channel_layer.group_send)(
                                'traffic_updates',
                                {
                                    'type': 'traffic_update',
                                    'data': traffic_data
                                }
                            )
                            self.stdout.write(f'Sent record {record_count + 1}: {index}')
                            record_count += 1
                            time.sleep(interval)
                self.stdout.write(self.style.SUCCESS('Simulation finished.'))
                return

            if not os.path.exists(dataset_path):
                self.stdout.write(self.style.ERROR(f'Dataset not found at {dataset_path}'))
                self.stdout.write(self.style.WARNING('Creating sample data for testing...'))
                self._create_sample_data(channel_layer, interval, limit)
                return

            # Read dataset in chunks
            record_count = 0
            for chunk in pd.read_csv(dataset_path, chunksize=1, encoding='latin1'):
                if limit > 0 and record_count >= limit:
                    break
                    
                # Process each row in the chunk
                for index, row in chunk.iterrows():
                    if limit > 0 and record_count >= limit:
                        break
                        
                    # Clean column names (remove spaces)
                    row.index = row.index.str.strip()
                    
                    # Convert row to dictionary
                    traffic_data = row.to_dict()
                    
                    # Send to WebSocket group
                    async_to_sync(channel_layer.group_send)(
                        'traffic_updates',
                        {
                            'type': 'traffic_update',
                            'data': traffic_data
                        }
                    )
                    
                    self.stdout.write(f'Sent record {record_count + 1}: {index}')
                    record_count += 1
                    
                    # Control sending rate
                    time.sleep(interval)
                    
        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f'Dataset not found at {dataset_path}'))
        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING('Simulation stopped by user.'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error during simulation: {str(e)}'))
        
        self.stdout.write(self.style.SUCCESS('Simulation finished.'))

    def _create_sample_data(self, channel_layer, interval, limit):
        """Create sample network traffic data for testing when dataset is not available"""
        import random
        
        sample_features = [
            'Destination Port', 'Flow Duration', 'Total Fwd Packets', 'Total Backward Packets',
            'Total Length of Fwd Packets', 'Total Length of Bwd Packets', 'Fwd Packet Length Max',
            'Fwd Packet Length Min', 'Fwd Packet Length Mean', 'Fwd Packet Length Std',
            'Bwd Packet Length Max', 'Bwd Packet Length Min', 'Bwd Packet Length Mean',
            'Bwd Packet Length Std', 'Flow Bytes/s', 'Flow Packets/s', 'Flow IAT Mean',
            'Flow IAT Std', 'Flow IAT Max', 'Flow IAT Min', 'Fwd IAT Total', 'Fwd IAT Mean',
            'Fwd IAT Std', 'Fwd IAT Max', 'Fwd IAT Min', 'Bwd IAT Total', 'Bwd IAT Mean',
            'Bwd IAT Std', 'Bwd IAT Max', 'Bwd IAT Min', 'Fwd PSH Flags', 'Bwd PSH Flags',
            'Fwd URG Flags', 'Bwd URG Flags', 'Fwd Header Length', 'Bwd Header Length',
            'Fwd Packets/s', 'Bwd Packets/s', 'Min Packet Length', 'Max Packet Length',
            'Packet Length Mean', 'Packet Length Std', 'Packet Length Variance', 'FIN Flag Count',
            'SYN Flag Count', 'RST Flag Count', 'PSH Flag Count', 'ACK Flag Count', 'URG Flag Count',
            'CWE Flag Count', 'ECE Flag Count', 'Down/Up Ratio', 'Average Packet Size',
            'Avg Fwd Segment Size', 'Avg Bwd Segment Size', 'Fwd Avg Bytes/Bulk',
            'Fwd Avg Packets/Bulk', 'Fwd Avg Bulk Rate', 'Bwd Avg Bytes/Bulk',
            'Bwd Avg Packets/Bulk', 'Bwd Avg Bulk Rate', 'Subflow Fwd Packets',
            'Subflow Fwd Bytes', 'Subflow Bwd Packets', 'Subflow Bwd Bytes', 'Init_Win_bytes_forward',
            'Init_Win_bytes_backward', 'act_data_pkt_fwd', 'min_seg_size_forward',
            'Active Mean', 'Active Std', 'Active Max', 'Active Min', 'Idle Mean',
            'Idle Std', 'Idle Max', 'Idle Min', 'Label'
        ]
        
        record_count = 0
        while limit == 0 or record_count < limit:
            # Generate random traffic data
            traffic_data = {}
            
            # Generate numeric features
            for feature in sample_features[:-1]:  # Exclude 'Label'
                if 'Port' in feature:
                    traffic_data[feature] = random.randint(1, 65535)
                elif 'Flag Count' in feature:
                    traffic_data[feature] = random.randint(0, 10)
                elif 'Length' in feature or 'Size' in feature:
                    traffic_data[feature] = random.randint(0, 1500)
                elif 'Duration' in feature:
                    traffic_data[feature] = random.randint(0, 1000000)
                elif 'Ratio' in feature:
                    traffic_data[feature] = random.uniform(0, 10)
                elif 'Mean' in feature or 'Std' in feature or 'Max' in feature or 'Min' in feature:
                    traffic_data[feature] = random.uniform(0, 1000)
                elif 's' in feature and '/' in feature:  # Rates (per second)
                    traffic_data[feature] = random.uniform(0, 100)
                else:
                    traffic_data[feature] = random.randint(0, 1000)
            
            # Add label (mostly normal traffic)
            traffic_data['Label'] = 'BENIGN' if random.random() > 0.1 else 'MALICIOUS'
            
            # Send to WebSocket group
            async_to_sync(channel_layer.group_send)(
                'traffic_updates',
                {
                    'type': 'traffic_update',
                    'data': traffic_data
                }
            )
            
            self.stdout.write(f'Sent sample record {record_count + 1}')
            record_count += 1
            
            # Control sending rate
            time.sleep(interval)
            
            # Break if we have a limit
            if limit > 0 and record_count >= limit:
                break
